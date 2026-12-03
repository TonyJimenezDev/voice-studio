"""Drive the running Studio (port 8010) through its real endpoints."""
import sys, time
from gradio_client import Client

c = Client("http://127.0.0.1:8010/", verbose=False)
api = c.view_api(return_format="dict", print_info=False)
print("endpoints:", sorted(api["named_endpoints"]))

def call(ep, *a):
    t = time.time()
    r = c.predict(*a, api_name=ep)
    print(f"{ep} ({time.time()-t:.1f}s):", r if not isinstance(r, (list, tuple)) else [str(x)[:110] for x in r])
    return r

call("/refresh_dropdowns")
r = call("/h_design", "Cheerful pirate captain, gravelly voice, booming laugh, theatrical.",
         "Ahoy there, matey! Welcome aboard the finest ship on the seven seas.", "English")
call("/h_save_design", "zz_test_Pirate", True, r[1])
call("/refresh_dropdowns")  # the browser chains this after Save
call("/h_find", "Pirate: Land ho!\nMia: Finally! I'm starving.\nGrandpa: Easy now, lass.\nNarrator: And so they landed.")
names = ["Pirate", "Mia", "Grandpa", "Narrator"] + [""] * 4
picks = ["zz_test_Pirate", "zz_test_Mia", "zz_test_Grandpa", "zz_test_Narrator"] + [None] * 4
call("/h_convo", "Pirate: Land ho! Drop the anchor, ye scallywags!\nMia: Finally! I'm starving.\n"
     "Grandpa: Easy now, lass. The island isn't going anywhere.\nNarrator: And so, at last, they landed.",
     "English", 0.45, *names, *picks)
call("/h_read", "zz_test_Pirate", "Voice's own",
     "Gather round. This is the tale of the Salty Gull.\n\nShe sailed from the north with a crew of nine. Only six came home.",
     0.25, 0.7)
call("/h_voice_info", "zz_test_Pirate")
# error path: unmapped character must fail with a clear message
try:
    call("/h_convo", "Pirate: Hi\nBob: Hello", "English", 0.45, "Pirate", "Bob", *[""] * 6,
         "zz_test_Pirate", None, *[None] * 6)
except Exception as e:
    print("expected error:", str(e)[:150])
