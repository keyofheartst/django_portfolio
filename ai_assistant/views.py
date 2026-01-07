from django.shortcuts import render

# Create your views here.
# ai_assistant/views.py

import json
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from ai_core.service import answer

@csrf_exempt
def chat(request):
    if request.method != "POST":
        return JsonResponse({"error": "POST only"}, status=405)

    data = json.loads(request.body)
    question = data.get("question", "").strip()

    if not question:
        return JsonResponse({"answer": "Please enter a question."})

    response = answer(question)
    return JsonResponse({"answer": response})
