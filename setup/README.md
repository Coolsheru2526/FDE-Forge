# Readiness Arena: setup and daily submit

## One time

1. Download `devpro.py` and `forge_save.py` from this `setup/` folder. Your Downloads folder is fine.
2. Open a terminal in that folder and run:

   ```
   python devpro.py setup
   ```

3. Press Enter for the Hub URL. Then paste your token (it starts with `FRG-`) and press Enter.
4. You should see `Hello <your name>`, and a new `genai\dashboard` folder in your user folder.

Done. You never type the token again. Keep your token private, like a password.

## Every day

1. **Unzip** the day's files into `genai\dayNN`, using the day's number (for example `genai\day11`).
2. **HTML lab (quiz):** open the quiz page, answer it, and click Download.
3. **Python lab:** put your name in the `NAME` line, exactly as it showed in the Hello line. Do basic, then stretch, then challenge. Run the lab script to the end, for example `python lab_day11.py`.
4. **Before 11:59 PM:** open a terminal in `genai\dashboard` and run the push with the day's number:

   ```
   python devpro.py push 11
   ```

5. **Check** your score and AI feedback on the dashboard, or run `python devpro.py status`.

## Good to know

- Your day score is quiz 30% + Python lab 70%. If the quiz file is missing, that part counts as 0.
- You can push again. Your best score counts. A push after 11:59 PM counts at 80%.
- Always add the day number to push. Without it, push sends the highest day it finds.
- Push finds your files in your `genai` folders (dashboard and every day folder) and in your Downloads folder. The quiz download and the lab result both land in Downloads.

## If something goes wrong

| You see | What to do |
|---|---|
| `Run python devpro.py setup first.` | Do the one-time steps. |
| `Cannot reach ...` | Check that you are online, then try again. |
| `Hub said: ...` about your token | Run setup again and paste the whole token, starting with `FRG-`. |
| `No lab JSON files found here or in Downloads` | Download the quiz and run the lab script first, then push again. |
| `No JSON files for Day NN` | Check the day number, and that the day's quiz and lab were saved. |
| A warning about your name | The `NAME` line in the lab must match your Hello name. Fix it, run the lab again, push again. |
| `ModuleNotFoundError: forge_save` | `forge_save.py` is missing from `genai\dashboard`. Copy it there. |
