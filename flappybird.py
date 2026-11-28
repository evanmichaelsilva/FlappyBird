import random
import time
import tkinter as tk


WIDTH = 900
HEIGHT = 420
FLOOR_Y = 350
PLAYER_SIZE = 34
PIPE_WIDTH = 72
PIPE_GAP = 155
GRAVITY = 1350
FLAP_SPEED = 460


class RandomDash:
    def __init__(self, root):
        self.root = root
        self.root.title("UFO Flap")
        self.root.resizable(False, False)
        self.root.configure(bg="#101126")

        tk.Label(
            root,
            text="UFO FLAP",
            font=("Arial", 19, "bold"),
            fg="#73f5ff",
            bg="#101126",
        ).pack(anchor="w", padx=12, pady=(10, 0))

        self.canvas = tk.Canvas(
            root,
            width=WIDTH,
            height=HEIGHT,
            bg="#171735",
            highlightthickness=2,
            highlightbackground="#6b56c8",
        )
        self.canvas.pack(padx=12, pady=8)
        self.canvas.bind("<Button-1>", lambda _event: self.flap())

        controls = tk.Frame(root, bg="#101126")
        controls.pack(fill="x", padx=12, pady=(0, 10))
        tk.Label(
            controls,
            text="Flap through the pipe gaps: Space / Up / W / click / tap",
            font=("Arial", 10),
            fg="#c4c2df",
            bg="#101126",
        ).pack(side="left")
        tk.Button(
            controls,
            text="Restart",
            command=self.reset,
            bg="#73f5ff",
            fg="#111126",
            activebackground="#a4fbff",
            font=("Arial", 10, "bold"),
            relief="flat",
            padx=12,
        ).pack(side="right")

        self.canvas.focus_set()
        self.root.bind("<KeyPress>", self.on_key_press)
        self.root.bind("<KeyRelease>", self.on_key_release)
        self.held_keys = set()

        self.started = False
        self.reset_state()
        self.last_time = time.perf_counter()
        self.draw()
        self.tick()

    def reset_state(self):
        self.player_x = 150
        self.player_y = HEIGHT // 2
        self.player_vy = 0
        self.obstacles = []
        self.score = 0
        self.next_pipe_x = WIDTH + 220
        self.game_over = False

    def reset(self):
        self.reset_state()
        self.started = True
        self.last_time = time.perf_counter()
        self.canvas.focus_set()

    def on_key_press(self, event):
        if event.keysym.lower() not in ("space", "up", "w"):
            return
        if event.keysym in self.held_keys:
            return
        self.held_keys.add(event.keysym)
        self.flap()

    def on_key_release(self, event):
        self.held_keys.discard(event.keysym)

    def flap(self):
        if not self.started or self.game_over:
            self.reset()
        self.player_vy = -FLAP_SPEED

    def add_pipe(self, x):
        gap_top = random.randint(45, FLOOR_Y - PIPE_GAP - 35)
        self.obstacles.append(
            {
                "x": x,
                "width": PIPE_WIDTH,
                "gap_top": gap_top,
                "gap_bottom": gap_top + PIPE_GAP,
                "scored": False,
            }
        )
        return PIPE_WIDTH

    @staticmethod
    def overlaps(a, b):
        return (
            a[0] < b[0] + b[2]
            and a[0] + a[2] > b[0]
            and a[1] < b[1] + b[3]
            and a[1] + a[3] > b[1]
        )

    def update(self, dt):
        speed = 230 + min(self.score * 4, 80)
        self.player_vy += GRAVITY * dt
        self.player_y += self.player_vy * dt

        for obstacle in self.obstacles:
            obstacle["x"] -= speed * dt
            if not obstacle["scored"] and obstacle["x"] + obstacle["width"] < self.player_x:
                obstacle["scored"] = True
                self.score += 1
        self.obstacles = [pipe for pipe in self.obstacles if pipe["x"] + pipe["width"] > -10]

        self.next_pipe_x -= speed * dt
        while self.next_pipe_x < WIDTH + 100:
            self.add_pipe(self.next_pipe_x)
            self.next_pipe_x += random.randint(260, 330)

        if self.player_y < 0 or self.player_y + PLAYER_SIZE > FLOOR_Y:
            self.game_over = True

        player_box = (
            self.player_x + 4,
            self.player_y + 4,
            PLAYER_SIZE - 8,
            PLAYER_SIZE - 8,
        )
        for pipe in self.obstacles:
            upper_pipe = (
                pipe["x"],
                0,
                pipe["width"],
                pipe["gap_top"] + 4,
            )
            lower_pipe = (
                pipe["x"],
                pipe["gap_bottom"] - 4,
                pipe["width"],
                FLOOR_Y - pipe["gap_bottom"] + 4,
            )
            if self.overlaps(player_box, upper_pipe) or self.overlaps(player_box, lower_pipe):
                self.game_over = True
                break

    def draw(self):
        canvas = self.canvas
        canvas.delete("all")

        canvas.create_rectangle(0, 0, WIDTH, FLOOR_Y, fill="#72cbe8", outline="")
        for cloud_x, cloud_y in ((95, 78), (365, 125), (655, 66), (825, 185)):
            canvas.create_oval(
                cloud_x,
                cloud_y,
                cloud_x + 62,
                cloud_y + 24,
                fill="#d9f6f7",
                outline="",
            )
            canvas.create_oval(
                cloud_x + 14,
                cloud_y - 12,
                cloud_x + 43,
                cloud_y + 17,
                fill="#d9f6f7",
                outline="",
            )

        for pipe in self.obstacles:
            x = pipe["x"]
            right = x + pipe["width"]
            gap_top = pipe["gap_top"]
            gap_bottom = pipe["gap_bottom"]
            pipe_fill = "#42bd59"
            pipe_edge = "#187a3b"

            canvas.create_rectangle(
                x + 6, 0, right - 6, gap_top - 16,
                fill=pipe_fill, outline=pipe_edge, width=3
            )
            canvas.create_rectangle(
                x, gap_top - 20, right, gap_top + 2,
                fill=pipe_fill, outline=pipe_edge, width=3
            )
            canvas.create_rectangle(
                x, gap_bottom - 2, right, gap_bottom + 20,
                fill=pipe_fill, outline=pipe_edge, width=3
            )
            canvas.create_rectangle(
                x + 6, gap_bottom + 16, right - 6, FLOOR_Y,
                fill=pipe_fill, outline=pipe_edge, width=3
            )

        x = self.player_x
        y = self.player_y
        canvas.create_oval(
            x + 1, y + 3, x + PLAYER_SIZE - 2, y + PLAYER_SIZE - 3,
            fill="#ffd34e", outline="#9b641f", width=2
        )
        canvas.create_oval(
            x + 19, y + 9, x + 27, y + 18,
            fill="white", outline="#714920", width=1
        )
        canvas.create_oval(
            x + 23, y + 12, x + 26, y + 16,
            fill="#24232c", outline=""
        )
        canvas.create_oval(
            x + 7, y + 19, x + 18, y + 28,
            fill="#fff1a6", outline="#b77c28", width=1
        )
        canvas.create_polygon(
            x + 28, y + 19, x + 39, y + 22, x + 28, y + 25,
            fill="#ff8b38", outline="#a94e27"
        )

        canvas.create_rectangle(0, FLOOR_Y, WIDTH, HEIGHT, fill="#d6b66e", outline="")
        canvas.create_rectangle(0, FLOOR_Y, WIDTH, FLOOR_Y + 12, fill="#77c84c", outline="")
        canvas.create_line(0, FLOOR_Y + 12, WIDTH, FLOOR_Y + 12, fill="#559f3d", width=2)
        canvas.create_text(
            WIDTH / 2,
            38,
            text=str(self.score),
            fill="white",
            font=("Arial", 28, "bold"),
        )

        if not self.started or self.game_over:
            canvas.create_rectangle(
                0, 0, WIDTH, HEIGHT, fill="#182733", stipple="gray50", outline=""
            )
            canvas.create_text(
                WIDTH / 2,
                175,
                text="GAME OVER" if self.game_over else "UFO FLAP",
                fill="#fff2a1",
                font=("Arial", 28, "bold"),
            )
            instruction = (
                f"Score: {self.score}  |  Tap or press Space to try again"
                if self.game_over
                else "Tap, click, or press Space to flap through the pipes"
            )
            canvas.create_text(
                WIDTH / 2,
                215,
                text=instruction,
                fill="#f5f4ff",
                font=("Arial", 14),
            )

    def tick(self):
        now = time.perf_counter()
        dt = min(now - self.last_time, 0.033)
        self.last_time = now

        if self.started and not self.game_over:
            self.update(dt)
        self.draw()
        self.root.after(16, self.tick)


if __name__ == "__main__":
    window = tk.Tk()
    game = RandomDash(window)
    window.mainloop()