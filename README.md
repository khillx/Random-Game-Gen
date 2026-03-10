```md
+---------------------------------------------------------------+
|                     Layer 1 — Presentation                    |
|   (HTML, CSS, User views, Forms, Templates, Static files)     |
+---------------------------------------------------------------+
                              |
                              v
+---------------------------------------------------------------+
|              Layer 2 — Controllers / Services                 |
|   GameController  UserController   GameService UserService    |
+---------------------------------------------------------------+
                              |
                              v
+---------------------------------------------------------------+
|             Layer 3 — Models & Repositories                   |
|   GameModel  UserModel   GameRepository  UserRepository       |
|                     Database / JSON / SQLite                  |
+---------------------------------------------------------------+

Layer 1 – Presentation (View Layer)

Includes:

HTML templates (templates/)
static UI files (static/)
Flask route entry points

Handles:

user actions
form input
displaying results

Interacts with Layer 2 by calling function that pass input/ button presses from html pages to call functions such as generateRandomgame() which return a game information via a game object to display

Layer 2 – Application + Business Layer (Controller + Service)

Includes:
Controllers (Flask route functions)

Service classes

Responsibilities:
receive requests from UI
validate input
run business logic
decide which views to return

Recieves inputs and data from Layer 1 and runs function that ineract with layer 3 to call database/ update information

Layer 3 – Data & Persistence (Model + Repository)

Includes:
Models (models/)
Repository classes (repositories/)
MySql storage

Responsibilities:
store data
read/write
map models to database
isolate persistence from the rest of the system

Stores information inside of the database, queries result, and more
