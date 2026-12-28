$root = "H:\laragon\www\dnt-crm"

Start-Process powershell -ArgumentList "-NoExit", "-Command", "cd '$root'; .\.venv\Scripts\activate; python manage.py runserver"
Start-Sleep -Seconds 2

#Start-Process powershell -ArgumentList "-NoExit", "-Command", "cd '$root'; .\.venv\Scripts\activate; uvicorn services.assistant_api.main:app --reload --port 8001"
#Start-Sleep -Seconds 1

Start-Process powershell -ArgumentList "-NoExit", "-Command", "cd '$root\frontend'; npm run dev"

