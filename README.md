MINI-ORM is a minimalistic Object Relational Mapper for SQL databases, written in Python.
ORM is a software abstraction layer that enables developers to interact with relational databases using object-oriented paradigms instead of writing raw SQL queries directly.
This project enables querying SQL databases comfortably from Python using Python functions, and hence no knowledge of SQL is required to use this project.

The project internally uses concepts such as:

- Abstract Syntax Trees (AST)
- Intermediate Representations (IR)
- Adapter Pattern
- Recursive Query Compilation
- Dialect Abstraction
to convert Python-based query expressions into final dialect-specific SQL query strings.

WORKING:

1) The user creates databases, tables, and their columns either directly or through class-based creation.
2) The databases, tables, and columns are registered internally in a specific data structure.
3) While querying, the internal Query Generation Engine looks into the specific data structures to build the final dialect-specific query string.
4) The final query is sent to the database through the specific SQL driver.
5) The results are retrieved.

This is my leisure project. 
I started this as a self-testament to my proficiency in Python, certain compiler design concepts, and OOP design principles. 
Will work on it further for further developments!!!
