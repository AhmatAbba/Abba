# Abba

This is a Django project that uses the API-SPORTS API to fetch football fixtures and display them on a website.

## Installation

1. Clone the repository
2. Install dependencies: `pip install -r requirements.txt`
3. Set up the database: `python manage.py migrate`
4. Create a superuser: `python manage.py createsuperuser`
5. Run the development server: `python manage.py runserver`

## Usage

Open [http://localhost:8000](http://localhost:8000) in your browser to view the football fixtures.

## API Key

The API key is stored in the `.env` file in the root directory.

## License

This project is licensed under the MIT License.