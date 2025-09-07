Casting Agency API

Short: A small Flask API for managing Movies and Actors with Auth0 RBAC authentication.
Endpoints

GET /actors — list all actors

POST /actors — create an actor (body: { "name", "age", "gender" })

PATCH /actors/<id> — update an actor

DELETE /actors/<id> — delete an actor

GET /movies — list all movies

POST /movies — create a movie (body: { "title", "release_date" } where release_date is ISO YYYY-MM-DD)

PATCH /movies/<id> — update a movie

DELETE /movies/<id> — delete a movie

RBAC / Permissions (in Auth0)

We use the following scopes / permissions:

get:actors, post:actors, patch:actors, delete:actors

get:movies, post:movies, patch:movies, delete:movies

Example roles and their permissions:

Casting Assistant: get:actors, get:movies

Casting Director: all Assistant permissions + post:actors, patch:actors, delete:actors, patch:movies

Executive Producer: all Director permissions + post:movies, delete:movies

Auth0 Setup (step-by-step)

In the Auth0 Dashboard → APIs → Create a new API:

Name: Casting Agency

Identifier: https://casting-agency/api

In the API → Permissions (Scopes): add the scopes above (e.g. get:actors, post:actors, etc.).

In the API Settings: enable RBAC and enable Add Permissions in the Access Token (so the permissions claim is present in access tokens).

In Auth0 → Applications → Create a Machine-to-Machine Application (or use an existing M2M app):

Authorize the app to access the Casting Agency API and grant the required scopes.

Record DOMAIN, CLIENT_ID, and CLIENT_SECRET.

Create Roles (Casting Assistant, Casting Director, Executive Producer) in Auth0 and assign the appropriate permissions and user/app assignments.

git clone <https://github.com/MustNet/casting_agency>
cd casting_agency

python -m venv venv
# macOS / Linux
source venv/bin/activate
# Windows PowerShell
venv\Scripts\Activate.ps1

# Frontend Test
URL: https://casting-agency-udacity-aa8e203e1f1c.herokuapp.com/
User for Login:
casting_assistant@gmail.com
casting_director@gmail.com
executive_producer@gmail.com

Password: udacity2025!

