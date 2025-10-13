from werkzeug.security import generate_password_hash

password = "<coloca_aqui_tu_contraseña>"

hashed_password = generate_password_hash(password)

print(hashed_password)
