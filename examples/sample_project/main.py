from . import utils, models


def run() -> None:
    user = models.User(id=1, name="Alice")
    greeting = utils.greet(user.name)
    print(greeting)


if __name__ == "__main__":
    run()

