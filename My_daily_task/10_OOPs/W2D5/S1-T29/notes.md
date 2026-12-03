# Python OOP, Packages & Virtual Environment

### Abstract Class – Shape
- Created an abstract `Shape` class using `ABC` and `@abstractmethod`.
- Implemented `Circle`, `Rectangle`, and `Triangle` child classes.
- Defined separate area calculations for each shape.

![alt text](image.png)

### Virtual Environment (venv)
- Created a virtual environment using Python.
- Learned how virtual environments isolate project dependencies.
- Checked the virtual environment folder structure.
- Identified that the current MSYS2 Python created a `bin` folder instead of the Windows `Scripts` folder.
- Troubleshot the activation issue.

**Commands:**

```powershell
python -m venv venv

Get-ChildItem .\venv -Force

Get-ChildItem .\venv\Scripts -Force

python -c "import sys; print(sys.executable); print(sys.platform)"

where.exe python
```

### Requirements.txt
- Learned to install project dependencies using pip.
- Used `pip freeze` to generate `requirements.txt`.
- Learned to install dependencies from the requirements file.

**Commands:**

```powershell
pip install sqlalchemy pytest

pip freeze > requirements.txt

pip install -r requirements.txt
```