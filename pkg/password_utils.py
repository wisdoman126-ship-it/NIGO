# # pkg/password_utils.py

# import re

# def strong_password(password):
#     if len(password) < 7:
#         return False

#     if not re.search(r"[A-Z]", password):
#         return False

#     if not re.search(r"[^A-Za-z0-9]", password):
#         return False

#     return True