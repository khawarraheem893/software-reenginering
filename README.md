# Library Management System — Re-Engineered
## Software Re-Engineering Final Project

### How to Run

1. Install dependencies:
   ```
   pip install flask
   ```

2. Run the app:
   ```
   python app.py
   ```

3. Open browser: http://127.0.0.1:5000

### Re-Engineering Concepts Applied

| Concept | Implementation |
|---------|---------------|
| Singleton Pattern | DatabaseManager class |
| Factory Pattern | LibraryItemFactory class |
| MVC Architecture | Models (BookModel, MemberModel), Views (templates/), Controller (routes) |
| Refactoring | Legacy console app → Web application |
| Legacy Migration | C-style Python → Flask/SQLite |
| Code Restructuring | Global variables → OOP classes |
| Technical Debt Removal | No validation → Full input validation |

### Before vs After (Re-Engineering)

**BEFORE (Legacy):**
- Console-based interface
- Global variables everywhere
- No error handling
- No data persistence (lost on exit)
- No design patterns
- Single file, unstructured

**AFTER (Re-Engineered):**
- Modern web interface (Bootstrap 5)
- OOP with Singleton + Factory patterns
- Full error handling with flash messages
- SQLite database (persistent)
- MVC architecture
- Modular, maintainable structure
