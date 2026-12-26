def handle(request):
    return "You said: " + request


while True:
    request = input("You: ")
    if request == "quit":
        break
    print("Assistant:",
           handle(request))
