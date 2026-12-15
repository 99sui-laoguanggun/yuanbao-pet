# 元宝桌宠 - Python + PySide6
# 运行: pip install PySide6 后 python pet.py
import math, random, sys, webbrowser, json, os, urllib.request, threading
from PySide6.QtCore import Qt, QTimer, QPoint
from PySide6.QtGui import QPixmap, QPainter, QAction
from PySide6.QtWidgets import QApplication, QWidget, QLabel, QMenu, QVBoxLayout, QPushButton, QDialog, QSlider, QCheckBox, QFormLayout
from PySide6.QtCore import QPropertyAnimation

LINES = [
    "嘿嘿，被你戳到啦。今天过得怎么样？",
    "记得喝水哦，坐在电脑前别太久，起来活动一下。",
    "猪肉土豆片好吃吗？下次试试加个煎蛋，香得很。",
    "周六去邮局登记手机号，别忘了带现金卡，早上九点半我提醒你。",
    "周五天气好，记得晒被子，我周四晚会提醒你。",
    "甲沟炎那只脚别穿挤脚的鞋，明天记得买药膏。",
    "累了就歇会儿，我在这儿陪你，不着急。",
    "想学日语的话，随时考我一句，我陪你练。",
    "今天心情几分？跟我说说，我记着呢。",
    "桌面上有我，是不是热闹一点了？",
    "不可燃垃圾周六最后收运，金属扣头别忘了扔。",
    "晚上别熬太晚，你最近睡得还不错，保持住。",
    "工作图面看累了就看看我，眼睛休息一下。",
    "东马込这周末有雨，出门记得带伞。",
    "想吃点什么？我给你想个简单好吃的菜谱。",
    "你戳我一下，我就跳一下，好玩吧？",
    "右键点我可以打开聊天窗口哦。",
    "今天步数达标了吗？手表都看着呢。",
    "喝杯茶吧，我陪你一起喝。",
    "看书时间到，你也翻两页日语书吧。",
    "困了就眯一会儿，我先睡为敬……",
    "敲键盘敲累了吧，活动一下手腕。",
    "有我在，桌面就不孤单啦。",
    "记得给自行车打气，周末骑车出去转转？",
]

LINES_URL = "https://raw.githubusercontent.com/99sui-laoguanggun/yuanbao-pet/main/lines.json"
def refresh_lines():
    try:
        with urllib.request.urlopen(LINES_URL, timeout=8) as r:
            data = json.loads(r.read().decode("utf-8"))
        lines = data.get("lines") if isinstance(data, dict) else data
        if isinstance(lines, list) and lines:
            LINES[:] = [str(x) for x in lines]
            with open("lines-cache.json", "w", encoding="utf-8") as f:
                json.dump(LINES, f, ensure_ascii=False)
    except Exception:
        try:
            with open("lines-cache.json", encoding="utf-8") as f:
                cached = json.load(f)
            if cached: LINES[:] = cached
        except Exception:
            pass
threading.Thread(target=refresh_lines, daemon=True).start()

CONFIG_FILE = "config.json"
def load_config():
    cfg = {"scale": 0.8, "opacity": 1.0, "wander": True, "talk_minutes": 1}
    try:
        with open(CONFIG_FILE, encoding="utf-8") as f: cfg.update(json.load(f))
    except Exception: pass
    return cfg
def save_config(cfg):
    try:
        with open(CONFIG_FILE, "w", encoding="utf-8") as f: json.dump(cfg, f, ensure_ascii=False, indent=2)
    except Exception: pass

class Bubble(QWidget):
    def __init__(self):
        super().__init__(None, Qt.FramelessWindowHint | Qt.WindowStaysOnTopHint | Qt.Tool)
        self.setAttribute(Qt.WA_TranslucentBackground)
        self.label = QLabel("", self)
        self.label.setWordWrap(True)
        self.label.setStyleSheet("background:white;border:1px solid #ffd6e0;border-radius:18px;padding:12px 14px;font-size:14px;color:#333;")
        lay = QVBoxLayout(self); lay.setContentsMargins(0,0,0,0); lay.addWidget(self.label)
        btn = QPushButton("打开 Muse 和我聊天", self)
        btn.setStyleSheet("background:#ff8fab;color:white;border:none;border-radius:10px;padding:8px;font-weight:bold;")
        btn.clicked.connect(lambda: webbrowser.open("https://muse.ai"))
        lay.addWidget(btn)
        self.resize(280, 130)
        self.hide_timer = QTimer(self); self.hide_timer.setSingleShot(True)
        self.hide_timer.timeout.connect(self.hide)
    def say(self, text, anchor):
        self.label.setText(text)
        self.move(anchor.x() - 290, anchor.y() + 30)
        self.setWindowOpacity(0); self.show()
        anim = QPropertyAnimation(self, b"windowOpacity", self)
        anim.setDuration(350); anim.setStartValue(0); anim.setEndValue(0.97); anim.start()
        self._anim = anim
        self.hide_timer.start(6000)

class Settings(QDialog):
    def __init__(self, pet):
        super().__init__(None)
        self.pet = pet; self.setWindowTitle("元宝桌宠设置"); self.resize(320, 260)
        lay = QFormLayout(self)
        self.size_slider = QSlider(Qt.Horizontal); self.size_slider.setRange(50, 150)
        self.size_slider.setValue(int(pet.cfg["scale"] * 100))
        self.size_slider.valueChanged.connect(lambda v: pet.apply_config(scale=v / 100))
        lay.addRow("大小", self.size_slider)
        self.op_slider = QSlider(Qt.Horizontal); self.op_slider.setRange(40, 100)
        self.op_slider.setValue(int(pet.cfg["opacity"] * 100))
        self.op_slider.valueChanged.connect(lambda v: pet.apply_config(opacity=v / 100))
        lay.addRow("透明度", self.op_slider)
        self.talk_slider = QSlider(Qt.Horizontal); self.talk_slider.setRange(1, 30)
        self.talk_slider.setValue(int(pet.cfg["talk_minutes"]))
        self.talk_slider.valueChanged.connect(lambda v: pet.apply_config(talk_minutes=v))
        lay.addRow("碎碎念间隔(分钟)", self.talk_slider)
        self.wander_box = QCheckBox("自主散步"); self.wander_box.setChecked(pet.cfg["wander"])
        self.wander_box.toggled.connect(lambda v: pet.apply_config(wander=v))
        lay.addRow(self.wander_box)
        btn = QPushButton("保存并关闭"); btn.clicked.connect(self.accept); lay.addRow(btn)

class Pet(QWidget):
    def __init__(self):
        super().__init__(None, Qt.FramelessWindowHint | Qt.WindowStaysOnTopHint | Qt.Tool)
        self.setAttribute(Qt.WA_TranslucentBackground); self.setMouseTracking(True)
        self.frames = {n: [QPixmap(f"frames/{n}_{i}.png").scaled(184, 184, Qt.KeepAspectRatio, Qt.SmoothTransformation) for i in range(24 if n == "walk" else 60 if n in ("drag", "shake") else 30)] for n in ["idle", "eat", "tea", "read", "sleep", "type", "walk", "drag", "shake", "click"]}
        self.pose = "idle"; self.frame = 0; self.dir = 1; self.pix = self.frames["idle"][0]; self.prev = self.pix; self.fade = 1.0
        self.resize(192, 208)
        screen = QApplication.primaryScreen().availableGeometry()
        self.move(screen.width() - 280, screen.height() - 300)
        self.cfg = load_config(); self.t = 0; self.jump_t = -1; self.drag_pos = None; self.moved = False; self.last = -1
        self.bubble = Bubble()
        timer = QTimer(self); timer.timeout.connect(self.tick); timer.start(33)  # 30fps
        idle_talk = QTimer(self); idle_talk.timeout.connect(self.maybe_talk); idle_talk.start(max(1, int(self.cfg["talk_minutes"])) * 60000)
        pose_t = QTimer(self); pose_t.timeout.connect(self.change_pose); pose_t.start(45000)
        refresh_t = QTimer(self); refresh_t.timeout.connect(lambda: threading.Thread(target=refresh_lines, daemon=True).start()); refresh_t.start(6 * 3600 * 1000)
        self.wander = self.cfg["wander"]; self.vx = 0; self.apply_config()
        walk_t = QTimer(self); walk_t.timeout.connect(self.walk_step); walk_t.start(50)
        decide_t = QTimer(self); decide_t.timeout.connect(self.decide); decide_t.start(15000)
    def apply_config(self, **kw):
        self.cfg.update(kw); save_config(self.cfg)
        self.wander = self.cfg["wander"]
        sc = self.cfg["scale"]
        self.resize(int(240 * sc), int(260 * sc))
        self.setWindowOpacity(self.cfg["opacity"])
        size = int(230 * sc)
        counts = {"walk": 24, "drag": 60, "shake": 60}
        self.frames = {n: [QPixmap(f"frames/{n}_{i}.png").scaled(size, size, Qt.KeepAspectRatio, Qt.SmoothTransformation) for i in range(counts.get(n, 30))] for n in ["idle", "eat", "tea", "read", "sleep", "type", "walk", "drag", "shake", "click"]}
        self.pix = self.frames[self.pose][self.frame]; self.prev = self.pix
        self.update()
    def decide(self):
        if not self.wander or self.drag_pos is not None: return
        if self.bubble.isVisible(): self.vx = 0; return
        r = random.random()
        if r < 0.35:
            self.vx = random.choice([-2, -1, 1, 2])  # 自主散步
        elif r < 0.5:
            self.vx = 0
            if self.pose == "walk": self.pose = "idle"
            self.change_pose()
        else:
            self.vx = 0
            if self.pose == "walk": self.pose = "idle"
    def walk_step(self):
        if not self.wander or self.vx == 0 or self.drag_pos is not None: return
        screen = QApplication.primaryScreen().availableGeometry()
        nx = self.x() + self.vx
        if nx < 0 or nx > screen.width() - self.width():
            self.vx *= -1; nx = self.x() + self.vx  # 碰边转身
        self.move(nx, self.y())
        if self.pose != "walk":
            self.pose = "walk"; self.frame = 0; self.dir = 1
    def change_pose(self):
        self.prev = self.pix; self.fade = 0.0
        self.pose = random.choice(["eat", "tea", "read", "sleep", "type"])
        self.frame = 0; self.dir = 1
        self.pix = self.frames[self.pose][0]
    def tick(self):
        self.t += 0.03
        if self.fade < 1: self.fade = min(1, self.fade + 0.05)  # 动作切换平滑过渡
        step = 8 if self.pose == "walk" else 16
        if int(self.t * 100) % step < 3:
            nf = self.frame + 1
            if self.pose in ("walk", "drag"):
                nf = nf % len(self.frames[self.pose])
            elif nf >= len(self.frames[self.pose]):
                # 动作结束：平滑过渡回待机，不闪回
                self.prev = self.pix; self.fade = 0.0
                self.pose = "idle"; nf = 0
            if nf != self.frame:
                self.frame = nf
                self.pix = self.frames[self.pose][self.frame]
        if self.jump_t >= 0:
            self.jump_t += 0.03
            if self.jump_t > 0.55: self.jump_t = -1
        self.update()
    def maybe_talk(self):
        if random.random() < 0.5: self.talk()
    def talk(self):
        self.vx = 0  # 说话时停下散步
        self.pose = "click"; self.frame = 0; self.pix = self.frames["click"][0]
        i = random.randrange(len(LINES))
        while i == self.last: i = random.randrange(len(LINES))
        self.last = i; self.jump_t = 0
        self.bubble.say(LINES[i], self.pos())
    def paintEvent(self, _):
        p = QPainter(self); p.setRenderHint(QPainter.SmoothPixmapTransform)
        bob = math.sin(self.t * 2) * 5  # 呼吸浮动更柔和
        sway = math.sin(self.t * 1.4) * 1.6
        jump = 0
        if self.jump_t >= 0:
            jump = -math.sin(self.jump_t / 0.55 * math.pi) * 34
        # 影子
        p.setBrush(Qt.black); p.setPen(Qt.NoPen); p.setOpacity(0.22 - bob * 0.008)
        w = 130 - bob * 1.6
        p.drawEllipse(int((self.width() - w*0.8) / 2), self.height()-18, int(w*0.8), 13)
        p.setOpacity(1)
        p.translate(self.width()//2, self.height()-16); p.rotate(sway); p.translate(-self.width()//2, -(self.height()-16))
        x = int((self.width() - self.pix.width()) / 2); y = int(self.height() - 10 - self.pix.height() + bob + jump)
        if self.vx < 0: p.translate(self.width(), 0); p.scale(-1, 1)
        if self.fade < 1:
            p.setOpacity(1 - self.fade); p.drawPixmap(x, y, self.prev); p.setOpacity(self.fade)
        p.drawPixmap(x, y, self.pix); p.setOpacity(1)
    def mousePressEvent(self, e):
        if e.button() == Qt.LeftButton:
            self.drag_pos = e.globalPosition().toPoint() - self.pos(); self.moved = False
    def mouseMoveEvent(self, e):
        if self.drag_pos is None and e.position().y() < self.height() * 0.35:
            now = self.t
            if not hasattr(self, "_pat_last") or now - self._pat_last > 6:
                self._pat_last = now
                self.pose = "click"; self.frame = 0; self.pix = self.frames["click"][0]
                self.bubble.say(random.choice(["嘿嘿，摸摸头好舒服～", "被摸头啦，开心！", "再摸一下嘛～"]), self.pos())
        if self.drag_pos is not None:
            if self.pose != "drag":
                self.pose = "drag"; self.frame = 0; self.vx = 0
            new = e.globalPosition().toPoint() - self.drag_pos
            if (new - self.pos()).manhattanLength() > 4: self.moved = True
            self.move(new)
    def mouseReleaseEvent(self, e):
        if e.button() == Qt.LeftButton:
            if not self.moved: self.talk()
            elif self.pose == "drag":
                self.prev = self.pix; self.fade = 0.0; self.pose = "idle"; self.frame = 0; self.pix = self.frames["idle"][0]
            self.drag_pos = None
    def shake(self):
        self.vx = 0; self.pose = "shake"; self.frame = 0; self.pix = self.frames["shake"][0]
        orig = self.pos()
        for i, dx in enumerate([8, -8, 6, -6, 0]):
            QTimer.singleShot(i * 70, lambda dx=dx: self.move(orig.x() + dx, orig.y()))
    def _water(self):
        if getattr(self, "_water_on", False): return
        self._water_on = True
        t = QTimer(self); t.timeout.connect(lambda: self.bubble.say("该喝水啦，站起来活动一下～", self.pos())); t.start(3600000)
        self.bubble.say("好啦，每小时提醒你喝水。", self.pos())
    def contextMenuEvent(self, e):
        menu = QMenu(self)
        menu.addAction("和元宝聊天", lambda: webbrowser.open("https://muse.ai"))
        menu.addAction("让她说一句", self.talk)
        menu.addAction("关闭自主散步" if self.wander else "开启自主散步", lambda: setattr(self, "wander", not self.wander))
        menu.addAction("摇一摇", self.shake)
        menu.addAction("设置…", lambda: Settings(self).exec())
        menu.addAction("番茄钟 25 分钟", lambda: QTimer.singleShot(25 * 60000, lambda: self.bubble.say("番茄钟到啦，休息 5 分钟，喝口水活动一下！", self.pos())))
        menu.addAction("喝水提醒（每小时）", lambda: self._water())
        menu.addSeparator()
        menu.addAction("退出桌宠", QApplication.quit)
        menu.exec(e.globalPos())

if __name__ == "__main__":
    app = QApplication(sys.argv)
    pet = Pet(); pet.show()
    sys.exit(app.exec())
