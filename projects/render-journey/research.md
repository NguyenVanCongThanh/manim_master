# Evidence

Read [runner.render](../../src/vizworkspace/engines/manim/runner.py) at baseline 2acc0f7. Lines 21–49 stage the MP4. Lines 50–53 check the subprocess and call probe before touching the destination. Lines 54–66 move the old directory aside, promote staging, restore on rename failure and remove the backup on success. The film depicts a rejected probe and a successful rerun. The retry represents an agent decision, never an automatic call. One dot stands for a file within its output directory. No claim of crash-proof atomic exchange.
