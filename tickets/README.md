# Django `tickets` App Implementation Instructions

This document defines the requirements and implementation tasks for a ticketing and support application. Read all sections before making changes, then implement the application completely within the existing Django project.

## 1. Main Goal

Build an app with the exact name `tickets`. Users must be able to submit their issues and requests as tickets, and replies must appear in the same ticket as a continuous conversation. All other users must also be able to view tickets and post replies to them.

The project is currently in the **Beta** phase. Therefore, access is intentionally unrestricted in this version:

- All users can view every ticket.
- All users can create new tickets.
- All users can reply to any ticket.
- All users can edit any ticket's information, including its status and priority.
- All users can view replies and, if reply editing/deletion is implemented, edit or delete replies written by other users as well.
- All users can delete any ticket.
- Do not enforce restrictions based on ticket ownership, user roles, groups, permission levels, `is_staff`, or `is_superuser`.

This open-access policy is an intentional decision for the Beta version only. Do not treat it as an appropriate design for a final production release or a public environment containing sensitive data.

## 2. Non-Negotiable Implementation Rules

1. **Every view must be a Class-Based View (CBV).** Function-Based Views (FBVs) are not allowed, even for small endpoints.
2. Use Django's standard features and Generic Class-Based Views where appropriate, such as `ListView`, `DetailView`, `CreateView`, `UpdateView`, `DeleteView`, and `FormView`.
3. For the reply form, you may use combinations such as `FormView` and `SingleObjectMixin`. Keep the implementation readable and consistent with established Django patterns.
4. Do not add mandatory authentication or permission restrictions to this app. Do not use `login_required`, `LoginRequiredMixin`, `PermissionRequiredMixin`, `UserPassesTestMixin`, or ownership checks to block operations.
5. Even though access is open, do not remove Django's basic protections: preserve input validation, CSRF protection, template escaping, and ORM usage. Use appropriate request methods such as POST for data-changing operations; never perform a state-changing operation through GET.
6. Do not create a new user model or change `AUTH_USER_MODEL`. Inspect the existing user model and make the app compatible with it.
7. Change only the files needed for the `tickets` app and its necessary integration with the project. Do not rewrite unrelated applications or their architecture.
8. Before creating any model, form, URL, or template, inspect the existing project structure to avoid duplicated or incompatible code.
9. Follow the project's existing Django version, naming conventions, base templates, URL structure, and coding style. Do not change package versions without a clear reason.
10. Implement and test the actual functionality. Do not create empty files or placeholder classes and consider the task complete.

## 3. Inspect the Project Before Making Changes

Before changing anything:

- Inspect the project's directory and file structure.
- Identify the Django version and main settings from the existing files.
- Check whether the `tickets` app already exists.
- Inspect `INSTALLED_APPS`, the project's root URL configuration, and the existing method for including application URLs.
- Inspect the user model and `AUTH_USER_MODEL`. Whether the project uses Django's default User model or a custom one, maintain compatibility with the existing configuration.
- Inspect the base template, message display mechanism, static-file structure, and existing UI components.
- If a similar ticket model or feature already exists, evaluate it before creating duplicates. Extend the existing implementation where appropriate.

After this inspection, make the required changes while minimizing modifications to other parts of the project.

## 4. Required Features

### 4.1. Ticket List

Create a list page that displays every ticket without filtering by ownership. At a minimum, show the following information for each ticket:

- Ticket title
- Submitter's name, or an appropriate label for a guest submitter
- Status
- Priority
- Creation date
- Last updated date/time

By default, order tickets by most recent activity or update, newest first. Add simple search and filters by status and priority if they fit the existing project structure. Use pagination if the number of tickets may become large.

### 4.2. Create a Ticket

The ticket creation form must include at least these fields:

- Required short title
- Required detailed description of the issue
- Priority
- Optional category, if appropriate

After successful submission, redirect the user to that ticket's detail page and display an appropriate success message.

### 4.3. Ticket Details and Conversation

The detail page must display the ticket's complete information and all of its replies. Display replies in chronological order. For each reply, show its text, author, and creation time.

Make the reply form available on this page or through a related route. Any user must be able to reply to any ticket. After a reply is submitted, redirect the user back to the same ticket's detail page so the new reply is visible.

### 4.4. Edit a Ticket

Allow users to edit a ticket's title, description, status, and priority. Every user must be able to edit every ticket; do not enforce ownership or role restrictions.

### 4.5. Status and Priority

Include at least the following statuses:

- `open` — Open
- `in_progress` — In progress
- `waiting_for_user` — Waiting for user
- `resolved` — Resolved
- `closed` — Closed

Include at least the following priorities:

- `low` — Low
- `normal` — Normal
- `high` — High
- `urgent` — Urgent

Store stable, predictable values in the database and display user-friendly labels in the UI. All users must be allowed to change a ticket's status and priority.

### 4.6. Replies

Each ticket can have multiple replies. Every reply must belong to a ticket and must contain at least its text and creation timestamp. Creating a reply must also update the ticket's last-updated timestamp.

If reply editing or deletion is implemented, these operations must not be restricted to the reply's author or to a particular role. Provide an appropriate confirmation page or message before deleting a ticket or reply.

### 4.7. Delete a Ticket

All users must be able to delete any ticket. Choose the behavior for related replies deliberately. Usually, cascading deletion of replies when their ticket is deleted is acceptable through an appropriate Django relationship. Ask the user for confirmation before deletion.

## 5. Suggested Data Models

This section provides a suggested design. It does not authorize ignoring existing models. If the project already has a similar structure, extend it without creating duplicate models.

### `Ticket` Model

Suggested fields:

- `title`: Ticket title
- `description`: Initial issue description
- `status`: Ticket status using `choices`
- `priority`: Ticket priority using `choices`
- `created_by`: Nullable relationship to `settings.AUTH_USER_MODEL`, if compatible with the project
- `contact_name`: Guest submitter's name, if needed
- `contact_email`: Guest submitter's email, if needed
- `created_at`: Automatically set creation timestamp
- `updated_at`: Automatically updated modification timestamp

### `TicketReply` or `TicketMessage` Model

Choose one of these names based on the project's naming conventions and use it consistently throughout the code. Suggested fields:

- `ticket`: ForeignKey to `Ticket` with a clear `related_name`
- `body`: Reply text
- `author`: Nullable relationship to `settings.AUTH_USER_MODEL`, if compatible with the project
- `author_name`: Author's name for guest replies, if needed
- `created_at`: Automatically set creation timestamp
- `updated_at`: Include this field if reply editing is supported

If the app is intended to be available to guest visitors as well, user relationship fields must be nullable, and guest name/email information should be stored appropriately. If the entire project already requires authentication to access the site, do not change that project-wide policy; simply do not introduce additional restrictions inside the `tickets` app.

Use `settings.AUTH_USER_MODEL` when defining model relationships. Do not hard-code references to `auth.User`.

## 6. Views and URL Structure

Every view must be a class. Align exact names and paths with the project's conventions, but implement at least the following operations:

| Operation | Suggested class |
|---|---|
| Display all tickets | `TicketListView(ListView)` |
| Display ticket details | `TicketDetailView(DetailView)` |
| Create a ticket | `TicketCreateView(CreateView)` |
| Edit a ticket | `TicketUpdateView(UpdateView)` |
| Delete a ticket | `TicketDeleteView(DeleteView)` |
| Submit a reply | `TicketReplyCreateView`, using `FormView` and `SingleObjectMixin` if appropriate |
| Edit a reply (if implemented) | An appropriate CBV, such as `UpdateView` |
| Delete a reply (if implemented) | `DeleteView` |

Use clear names and an app URL namespace. Suggested URL names:

- `tickets:ticket_list`
- `tickets:ticket_detail`
- `tickets:ticket_create`
- `tickets:ticket_update`
- `tickets:ticket_delete`
- `tickets:reply_create`

Add reply-edit and reply-delete URL names if those features are implemented. All links and redirects must use URL names rather than hard-coded paths.

## 7. Forms and Validation

- Use `ModelForm` for forms based on models.
- Explicitly define editable fields. Do not use `fields = "__all__"` without reviewing the consequences.
- System fields such as creation timestamps and last-modified timestamps must not be submitted through user forms.
- Titles, descriptions, and reply text must not be empty or consist only of whitespace.
- Respect field lengths and model-level constraints.
- Display form errors in clear, user-friendly language. If the project has an existing translation or localization convention, follow it.
- For authenticated users, set the author from `request.user`. For guests, if guest access is supported by the project, store optional name/email information as appropriate. Authentication status may be used to record author information, but never to grant or deny permissions.

## 8. Templates and User Interface

Build a simple, organized, responsive interface. Prioritize usability over visual complexity.

Align the required templates with the project's existing structure. If no convention exists, a structure like this is suitable:

```text
tickets/
    templates/
        tickets/
            ticket_list.html
            ticket_detail.html
            ticket_form.html
            ticket_confirm_delete.html
            reply_form.html
            reply_confirm_delete.html
```

- If the project has a `base.html`, extend that template.
- Forms must include a CSRF token.
- Display form errors, success messages, and an empty state when there are no tickets.
- Display statuses and priorities with clear, user-friendly labels.
- Visually distinguish ticket information from its replies on the detail page.
- Provide a clear delete button or link with a confirmation step.
- Avoid adding heavy CSS/JavaScript dependencies without a real need.

## 9. Beta Access Policy

This section is especially important and must be followed throughout the entire app:

- No ticket is private; all tickets are visible to everyone who can access the app.
- Tickets are not restricted to their creators; everyone can edit or delete any ticket.
- Everyone can reply to every ticket.
- Everyone can change the status and priority of every ticket.
- Do not use support/user roles to restrict access.
- Do not use checks such as `ticket.created_by == request.user` to prevent access.
- Being unauthenticated must not automatically cause a request to be rejected. If the project permits guest access, forms should also support guest users.

However, open access does not mean removing validation or Django's basic protections. This version intentionally has no role-based or ownership-based authorization.

## 10. Project Integration

- If the `tickets` app does not exist, create it in the appropriate location using the project's standard method.
- Add the app to `INSTALLED_APPS` only if necessary.
- Include the app's URLs in the project's root URL configuration without breaking existing routes.
- Reuse the existing base template and shared components.
- If the project has a main navigation menu, add an appropriate link to the ticket list. Do not unnecessarily redesign the overall UI.
- Create the required migrations.
- Do not weaken or modify project-wide security settings to make this app easier to implement.

## 11. Required Tests

Write tests for the core functionality. At a minimum, verify the following scenarios:

1. The ticket list is visible to users.
2. Creating a ticket with valid data succeeds.
3. Creating a ticket with an empty title or description is rejected.
4. Ticket details can be viewed.
5. User A can view a ticket created by User B.
6. User A can edit a ticket created by User B.
7. User A can reply to a ticket created by User B.
8. The new reply appears on the ticket detail page.
9. The ticket's `updated_at` is updated after a reply is submitted.
10. Any user can change a ticket's status and priority.
11. Ticket deletion follows the chosen behavior, and related replies are handled correctly.
12. If guest access is supported, creating and viewing tickets and replies without logging in works correctly.
13. No operation is blocked because a user is not the owner or does not have a particular role.

Use Django's built-in testing tools and run the tests. If a test fails, identify and fix the cause. Do not hide or ignore test failures.

## 12. Implementation Order

Follow these steps in order:

1. Inspect the project and related apps.
2. Summarize the existing structure and conventions, and identify the files that need to change.
3. Design the required models and relationships with minimal disruption.
4. Implement the models, forms, CBVs, and URLs.
5. Build the templates and UI, integrating them with the existing base template.
6. Integrate the app into the project and create migrations.
7. Write and run the required tests.
8. Fix any issues and verify the main user flows.
9. At the end, report the files created/modified, implemented features, migration commands, and test results.

For minor ambiguities, make a reasonable technical decision based on the existing project conventions and continue without stopping. Ask a question only when proceeding without an answer would likely cause data loss or a significant architectural change.

## 13. Final Acceptance Criteria

The task is complete only when:

- The `tickets` app is fully integrated and runnable in the project.
- Users can create tickets, view the ticket list and details, and reply to tickets.
- Ticket editing, status/priority changes, and deletion are available.
- All users have access to all tickets and the defined operations, with no ownership- or role-based restrictions.
- Every view uses a Class-Based View.
- Templates are integrated with the existing project structure and all routes work correctly.
- Migrations run successfully.
- The core tests pass.
- No unrelated app or feature has been broken.

**Expected deliverable:** The complete, runnable `tickets` app implemented in the project, including migrations, templates, and tests—not merely a demo or theoretical example.
