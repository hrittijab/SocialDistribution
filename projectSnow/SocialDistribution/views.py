from django.shortcuts import render

# Create your views here.
def following(request):
    return render(request, "following.html")