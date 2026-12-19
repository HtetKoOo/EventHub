# EventHub Backend Service

Django 5 + Django REST Framework API for the EventHub conference platform.

## Setup
```bash
python -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate
pip install -r requirements.txt
python manage.py migrate
python manage.py seed           # sample data
python manage.py createsuperuser
python manage.py runserver
```

## Endpoints (base: /api/)
| Method | URL | Description |
|---|---|---|
| POST | auth/register/ | Sign up (email + password) |
| POST | auth/login/ | Get token (`username` = your email) |
| GET | auth/me/ | Current user |
| GET/POST | categories/ | List / create categories |
| GET/POST | events/ | List (filters) / create events |
| GET/PUT/PATCH/DELETE | events/{id}/ | Retrieve / update / delete |
| POST | events/{id}/register/ | Register as attendee |
| GET | events/affordable/ | price < 50 OR category web-dev |
| GET | events/over-capacity/ | attendees > max_capacity |

Filters: `?category=web-dev&min_price=0&max_price=50&search=django&ordering=-price`

Auth header: `Authorization: Token <token>`

## Tests
```bash
python manage.py test
```
Postman: import `EventHub_API_Tests.postman_collection.json` and click **Run collection**.
