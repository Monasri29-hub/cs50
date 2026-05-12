from google import genai

# 🔑 Replace with your API key
client = genai.Client(api_key="AIzaSyBqqZyBiUsFYb77M4AWKhixOLuoVgD4CVI")

for m in client.models.list():
    print(m.name)