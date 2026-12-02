import logging
from functools import lru_cache
from pathlib import Path
from django.conf import settings
from google import genai
from google.genai import errors, types

logger = logging.getLogger(__name__)
KNOWLEDGE_DIR = Path(__file__).resolve().parent / "knowledge_base"

FALLBACK_MODELS = [
    "gemini-3.5-flash-lite",
    "gemini-3.8-flash",
]

_client = None


class GeminiChatError(Exception):
    def __init__(self, user_message: str, status_code: int = 500):
        self.user_message = user_message
        self.status_code = status_code
        super().__init__(user_message)


def get_gemini_client():
    global _client
    if _client is None:
        if not settings.GEMINI_API_KEY:
            raise GeminiChatError(
                "سرویس دستیار هوشمند هنوز پیکربندی نشده است (کلید API تنظیم نشده)",
                status_code=503,
            )
        _client = genai.Client(
            api_key=settings.GEMINI_API_KEY,
            # Timeout is in milliseconds (20s) to prevent hung WSGI workers
            http_options=types.HttpOptions(timeout=20_000),
        )
    return _client


@lru_cache(maxsize=1)
def load_zar_knowledge() -> str:
    if not KNOWLEDGE_DIR.exists():
        return "اطلاعاتی یافت نشد"

    texts = []

    files = sorted(
        list(KNOWLEDGE_DIR.glob("*.txt"))
        + list(KNOWLEDGE_DIR.glob("*.md"))
    )

    for file_path in files:
        content = file_path.read_text(encoding="utf-8").strip()

        if content:
            texts.append(f"--- منبع: {file_path.name} ---\n{content}")

    return "\n\n".join(texts) if texts else "اطلاعاتی یافت نشد"


def get_system_instruction() -> str:
    knowledge = load_zar_knowledge()
    return f"""تو دستیار هوشمند پشتیبانی وب‌سایت «گروه صنعتی و پژوهشی زر» هستی.
قوانین بسیار مهم:
1. فقط و فقط به زبان فارسی پاسخ بده (حتی اگر کاربر انگلیسی تایپ کرد).
2. لحن تو باید محترمانه، کوتاه، مفید و رسمی باشد.
3. فقط بر اساس «اطلاعات مرجع» زیر پاسخ بده. اگر جواب سوالی در متن زیر نبود، از خودت چیزی نساز و بگو: متاسفانه اطلاعات دقیقی در این مورد ندارم، لطفاً از بخش تیکت پشتیبانی با ما تماس بگیرید.

اطلاعات مرجع گروه زر:
{knowledge}
"""


def _build_contents(user_message: str, history: list[dict] | None) -> list[types.Content]:
    contents = []
    expected_role = "user"

    if isinstance(history, list):
        for turn in history[-10:]:
            if not isinstance(turn, dict):
                continue
            role = turn.get("role")
            text = turn.get("text")
            if role == expected_role and isinstance(text, str) and text.strip():
                contents.append(
                    types.Content(role=role, parts=[types.Part.from_text(text=text)])
                )
                expected_role = "model" if expected_role == "user" else "user"

    # Gemini requires the final turn to be "user" and alternating roles
    if contents and contents[-1].role == "user":
        contents.pop()

    contents.append(
        types.Content(role="user", parts=[types.Part.from_text(text=user_message)])
    )
    return contents


def ask_zar_bot(user_message: str, history: list[dict] | None = None) -> str:
    client = get_gemini_client()
    contents = _build_contents(user_message, history)
    config = types.GenerateContentConfig(
        system_instruction=get_system_instruction(),
    )

    last_exception = None

    for model_name in FALLBACK_MODELS:
        try:
            response = client.models.generate_content(
                model=model_name,
                contents=contents,
                config=config,
            )
            text = getattr(response, "text", None)
            if text:
                return text
            raise GeminiChatError("پاسخ معتبری از هوش مصنوعی دریافت نشد", status_code=502)

        except errors.ServerError as e:
            logger.warning("Gemini server error on %s: %s", model_name, e)
            last_exception = e
            continue

        except errors.ClientError as e:
            if e.code in (429, 404):
                logger.warning("Gemini fallback triggered (%s) on %s", e.code, model_name)
                last_exception = e
                continue
            if e.code == 403:
                raise GeminiChatError("دسترسی سرور به سرویس هوش مصنوعی محدود شده است (خطای ۴۰۳)", status_code=403)
            if e.code == 400:
                raise GeminiChatError("کلید ارتباطی یا درخواست ارسالی به هوش مصنوعی نامعتبر است (خطای ۴۰۰)", status_code=400)
            raise GeminiChatError("خطا در پردازش درخواست شما رخ داد", status_code=e.code or 400)

        except GeminiChatError:
            raise

        except Exception:
            logger.exception("Unexpected network/SDK error on %s", model_name)
            raise GeminiChatError(
                "عدم امکان برقراری ارتباط شبکه با سرویس هوش مصنوعی. لطفاً اتصال سرور را بررسی کنید",
                status_code=503,
            )

    if isinstance(last_exception, errors.ClientError) and last_exception.code == 429:
        raise GeminiChatError(
            "تعداد درخواست‌ها بیش از حد مجاز است. لطفاً یک دقیقه دیگر دوباره تلاش کنید",
            status_code=429,
        )

    raise GeminiChatError(
        "سرورهای هوش مصنوعی در حال حاضر پاسخگو نیستند. لطفاً کمی بعد تلاش کنید",
        status_code=503,
    )