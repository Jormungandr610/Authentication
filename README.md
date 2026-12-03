# Daybook

A private journal built with Django. Users can register, log in, and manage entries that belong only to their account. New accounts are assigned to the **Journal Members** group, which grants the journal's entry permissions; entry queries are additionally scoped to the signed-in owner.

## Run locally

```powershell
python -m pip install -r requirements.txt
python manage.py migrate
python manage.py runserver
```

Open http://127.0.0.1:8000/ and create an account. The Django admin is available at `/admin/` after creating a staff user with `python manage.py createsuperuser`.

## Included

- Signup, login, and POST-based logout
- Private entry create, list, detail, update, and delete pages
- ModelForms and Django password validation
- User-to-entry foreign key with cascading deletion
- Group-backed model permissions plus owner-scoped queries
- Django admin registration for journal entries
