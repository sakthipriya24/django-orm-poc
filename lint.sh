#!/bin/sh

echo "Running Django checks..."
python manage.py check

echo "Running isort..."
isort .

echo "Running black..."
black .

echo "Running flake8..."
flake8 .

echo "All checks completed ✅"
