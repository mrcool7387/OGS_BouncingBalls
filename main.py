import customtkinter as ctk
import tkinter as tk
import random, json, os, time
from datetime import datetime

CONFIG = {
    "colors": {
        "Red": "#ff4d4d",
        "Blue": "#4d79ff",
        "Green": "#33cc33",
        "Yellow": "#ffff4d",
        "Purple": "#b366ff"
    },
    "defaults": {
        "size": 20,
        "velocityX": 2.0,
        "velocityY": 2.0,
        "speed": 1.0,
        "bounce_strength": 0.9
    },
    "limits": {
        "min_size": 5,
        "max_size": 100,
        "min_speed": 0.1,
        "max_speed": 5.0
    },
    "clock_font_size": 24
}


class Ball:
    _id_counter = 1

    def __init__(self, name, color, size, vx, vy, spd, bounce):
        self.id = Ball._id_counter
        Ball._id_counter += 1

        self.name = name
        self.color = color
        self.size = int(size)
        self.vx = float(vx)
        self.vy = float(vy)
        self.speed = float(spd)
        self.bounce_strength = float(bounce)
        self.points = 0

        self.x = random.randint(self.size, 600 - self.size)
        self.y = random.randint(self.size, 400 - self.size)

    def to_dict(self):
        return {
            "id": self.id,
            "name": self.name,
            "color": self.color,
            "size": self.size,
            "velocityX": self.vx,
            "velocityY": self.vy,
            "speed": self.speed,
            "bounce_strength": self.bounce_strength,
            "points": self.points
        }


class BallApp(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.title("CTk Bouncing Balls")
        self.geometry("800x600")
        self.resizable(False, False)

        self.canvas = tk.Canvas(self, bg="black", width=800, height=600)
        self.canvas.pack(fill="both", expand=True)

        self.balls = []
        self.last_save = 0

        self.bind("<Control-Key-1>", lambda e: self.open_ball_editor(mode="add"))
        self.bind("<Control-Key-2>", lambda e: self.open_ball_editor(mode="edit"))
        self.bind("<Control-Key-3>", lambda e: self.open_ball_editor(mode="delete"))

        self.after(30, self.update_frame)
        self.clock_label = None
        self.draw_clock()

    def open_ball_editor(self, mode="add"):
        win = ctk.CTkToplevel(self)
        win.title(f"{mode.capitalize()} Ball")
        win.geometry("400x500")

        if mode in ["edit", "delete"]:
            ctk.CTkLabel(win, text="Select Ball:").pack(pady=5)
            ball_selector = ctk.CTkOptionMenu(
                win,
                values=[
                    f"{b.id} | {b.name} | {b.color}" for b in self.balls
                ]
            )
            ball_selector.pack(pady=5)

        # shared fields for add/edit
        entries = {}
        for key, default in CONFIG["defaults"].items():
            frame = ctk.CTkFrame(win)
            frame.pack(pady=4, fill="x")
            ctk.CTkLabel(frame, text=key.capitalize()).pack(side="left", padx=5)
            ent = ctk.CTkEntry(frame)
            ent.insert(0, str(default))
            ent.pack(side="right", padx=5, fill="x", expand=True)
            entries[key] = ent

        ctk.CTkLabel(win, text="Name").pack(pady=5)
        name_entry = ctk.CTkEntry(win)
        name_entry.pack()

        ctk.CTkLabel(win, text="Color").pack(pady=5)
        color_selector = ctk.CTkOptionMenu(
            win,
            values=list(CONFIG["colors"].keys())
        )
        color_selector.pack()

        def confirm():
            if mode == "add":
                color = CONFIG["colors"][color_selector.get()]
                self.add_ball(
                    name_entry.get(),
                    color,
                    entries["size"].get(),
                    entries["velocityX"].get(),
                    entries["velocityY"].get(),
                    entries["speed"].get(),
                    entries["bounce_strength"].get()
                )
            elif mode == "edit":
                sel = ball_selector.get()
                if not sel:
                    return
                sel_id = int(sel.split("|")[0].strip())
                b = next((ball for ball in self.balls if ball.id == sel_id), None)
                if b:
                    b.name = name_entry.get()
                    b.color = CONFIG["colors"][color_selector.get()]
                    b.size = int(entries["size"].get())
                    b.vx = float(entries["velocityX"].get())
                    b.vy = float(entries["velocityY"].get())
                    b.speed = float(entries["speed"].get())
                    b.bounce_strength = float(entries["bounce_strength"].get())
            elif mode == "delete":
                sel = ball_selector.get()
                if not sel:
                    return
                sel_id = int(sel.split("|")[0].strip())
                self.balls = [b for b in self.balls if b.id != sel_id]

            win.destroy()

        ctk.CTkButton(win, text="Confirm", command=confirm).pack(pady=10)

    def add_ball(self, name, color, size, vx, vy, spd, bounce):
        b = Ball(name, color, size, vx, vy, spd, bounce)
        self.balls.append(b)

    def draw_clock(self):
        if self.clock_label:
            self.clock_label.destroy()
        now = datetime.now().strftime("%H:%M:%S")
        font = ("font.ttf", CONFIG["clock_font_size"]) if os.path.exists("font.ttf") else ("Arial", CONFIG["clock_font_size"])
        self.clock_label = self.canvas.create_text(
            400, 30, text=now, fill="white", font=font
        )

    def update_frame(self):
        self.canvas.delete("all")
        self.draw_clock()

        for ball in self.balls:
            ball.x += ball.vx * ball.speed
            ball.y += ball.vy * ball.speed

            # wall collision
            if ball.x - ball.size <= 0 or ball.x + ball.size >= 800:
                ball.vx *= -ball.bounce_strength
                ball.points += 1
            if ball.y + ball.size >= 600:
                ball.vy *= -ball.bounce_strength
                ball.points += 1

            # gravity
            ball.vy += 0.1

            # ball-ball collision
            for other in self.balls:
                if other == ball:
                    continue
                dx, dy = other.x - ball.x, other.y - ball.y
                dist = (dx ** 2 + dy ** 2) ** 0.5
                if dist < ball.size + other.size:
                    ball.vx, other.vx = -ball.vx, -other.vx
                    ball.vy, other.vy = -ball.vy, -other.vy
                    ball.points += 1
                    other.points += 1

            # detect stuck (inside wall or another ball)
            if (ball.x - ball.size < 0 or ball.x + ball.size > 800 or
                ball.y + ball.size > 600 or
                any(((other != ball) and ((ball.x - other.x) ** 2 + (ball.y - other.y) ** 2) < (ball.size + other.size) ** 2) for other in self.balls)):
                ball.x = random.randint(ball.size, 800 - ball.size)
                ball.y = random.randint(ball.size, 600 - ball.size)

            # draw ball
            self.canvas.create_oval(
                ball.x - ball.size, ball.y - ball.size,
                ball.x + ball.size, ball.y + ball.size,
                fill=ball.color, outline=""
            )
            self.canvas.create_text(ball.x, ball.y, text=ball.name, fill="white")

        # periodic JSON save
        if time.time() - self.last_save > 5:
            self.save_to_json()
            self.last_save = time.time()

        self.after(30, self.update_frame)

    def save_to_json(self):
        data = [b.to_dict() for b in self.balls]
        with open("balls.json", "w") as f:
            json.dump(data, f, indent=2)


if __name__ == "__main__":
    ctk.set_appearance_mode("dark")
    app = BallApp()
    app.mainloop()
