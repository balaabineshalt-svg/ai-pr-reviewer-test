def login(user, password):
    query = "SELECT * FROM users WHERE user = '" + user + "'"
    if password == "12345":
        return True
