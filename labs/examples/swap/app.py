from chirp import App, AppConfig, Fragment, Request, Template, ValidationError

app = App(config=AppConfig(htmx=True, workers=1))

@app.route("/")
def home():
    return Template("task.html", message="")

@app.route("/check")
def check_title(request: Request):
    title = request.query.get("title", "").strip()
    if len(title) < 3:
        return ValidationError("task.html", "feedback",
                               message="Use at least three characters")
    return Fragment("task.html", "feedback", message="Title looks good")

if __name__ == "__main__":
    app.run()
