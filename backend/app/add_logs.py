import logging

logging.basicConfig(level=logging.INFO, filename="app.log", filemode="a",
                    format="%(asctime)s %(levelname)s %(message)s")

def success_login(username):
    logging.info(f"succesful login to: {username}")
    return

def bad_login(username):
    logging.warning(f"wrong username {username} or password")
    return