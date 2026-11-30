import os
from unrotting.icon import save_ico

os.makedirs("assets", exist_ok=True)
save_ico(os.path.join("assets", "unrotting.ico"))
print("assets/unrotting.ico yazildi")
