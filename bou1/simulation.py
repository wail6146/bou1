import pygame
import time
import os
import wave
import math
import struct

# هاد يدير سيمولا سيون نتاع اصوات بزاف فآن واحد

def make_tone(path, freq=440, dur=1.0, vol=0.5):
    if os.path.exists(path):
        return
    sr = 44100
    n = int(sr * dur)
    with wave.open(path, "w") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(sr)
        for i in range(n):
            t = i / sr
            v = int(32767 * vol * math.sin(2 * math.pi * freq * t))
            w.writeframesraw(struct.pack("<h", v))


# هذا الكود يدير نظام محاكاة صوتي متعدد الإيجنتس 
class Agent:
    def __init__(self, name, path, vol=1.0):
        self.name = name
        self.path = path
        self.vol = vol
        if not os.path.exists(path):
            raise FileNotFoundError(path)
        self.snd = pygame.mixer.Sound(path)
        self.snd.set_volume(self.vol)
        self.ch = None
        self.playing = False

    def play(self, loops=0, fade_ms=0):
        if self.playing:
            return
        self.ch = self.snd.play(loops=loops, fade_ms=fade_ms)
        if self.ch:
            self.playing = True
            print(f"{self.name} start")

    def stop(self, fade_ms=0):
        if self.playing and self.ch:
            if fade_ms > 0:
                self.snd.fadeout(fade_ms)
            else:
                self.ch.stop()
            self.playing = False
            print(f"{self.name} stop")

    def tick(self, t):
        if self.playing and self.ch and not self.ch.get_busy():
            self.playing = False
            print(f"{self.name} done")


class EnvAgent(Agent):
    def start(self):
        self.play(loops=-1, fade_ms=800)

    def tick(self, t):
        super().tick(t)


# هنا درنا الوقت ليخدم فيه الوكيل ايجنتس و وختاه يحبس
class TimedAgent(Agent):
    def __init__(self, name, path, start_t, dur=None, vol=1.0):
        super().__init__(name, path, vol)
        self.start_t = start_t
        self.dur = dur
        self.started = False
        self.finished = False

    def tick(self, t):
        super().tick(t)
        if not self.started and not self.finished and t >= self.start_t:
            self.play()
            self.started = True
        if self.started and not self.finished and self.dur is not None:
            if t >= self.start_t + self.dur:
                self.stop(fade_ms=400)
                self.finished = True


# هاد الكلاص هي اللي كتشير السيمولا سيون كاملة والوقت
class Sim:
    def __init__(self):
        pygame.mixer.init(frequency=44100, size=-16, channels=2, buffer=2048)
        pygame.mixer.set_num_channels(16)
        self.agents = []
        self.t0 = 0.0
        self.running = False

    def add(self, a):
        self.agents.append(a)

    def run(self, limit=None):
        self.t0 = time.time()
        self.running = True
        print("sim start")

        for a in self.agents:
            if isinstance(a, EnvAgent):
                a.start()

        try:
            while self.running:
                now = time.time()
                t = now - self.t0
                for a in self.agents:
                    a.tick(t)
                if limit is not None and t >= limit:
                    print("sim limit")
                    self.running = False
                time.sleep(0.05)
        finally:
            self.close()

    def close(self):
        for a in self.agents:
            a.stop()
        pygame.mixer.quit()
        print("sim end")


# هنا يبدا البرغرام
if __name__ == "__main__":
    if not os.path.exists("assets"):
        os.makedirs("assets")


    make_tone("assets/river.wav", 120, 5.0, 0.3)
    make_tone("assets/birds.wav", 900, 2.0, 0.25)
    make_tone("assets/a1.wav", 440, 3.0, 0.5)
    make_tone("assets/a2.wav", 554, 3.0, 0.5)
    make_tone("assets/a3.wav", 659, 3.0, 0.5)
    make_tone("assets/a4.wav", 740, 3.0, 0.5)
    make_tone("assets/a5.wav", 880, 3.0, 0.5)
    make_tone("assets/a6.wav", 330, 3.0, 0.5)
    make_tone("assets/a7.wav", 262, 3.0, 0.5)

    sim = Sim()

    # لانفيرونمون: نهر وطيور
    river = EnvAgent("river", "assets/river.wav", vol=0.3)
    birds = EnvAgent("birds", "assets/birds.wav", vol=0.15)

    # ikh hg;mghx dqyg hgz;j gl$, lp$$, jk^l jydvih 
    a1 = TimedAgent("agent1", "assets/a1.wav", start_t=0.0, dur=180.0, vol=0.6)
    a2 = TimedAgent("agent2", "assets/a2.wav", start_t=30.0, dur=60.0, vol=0.6)
    a3 = TimedAgent("agent3", "assets/a3.wav", start_t=120.0, dur=120.0, vol=0.6)
    a4 = TimedAgent("agent4", "assets/a4.wav", start_t=10.0, dur=45.0, vol=0.6)
    a5 = TimedAgent("agent5", "assets/a5.wav", start_t=60.0, dur=30.0, vol=0.6)
    a6 = TimedAgent("agent6", "assets/a6.wav", start_t=150.0, dur=60.0, vol=0.6)
    a7 = TimedAgent("agent7", "assets/a7.wav", start_t=200.0, dur=30.0, vol=0.6)

    sim.add(river)
    sim.add(birds)
    sim.add(a1)
    sim.add(a2)
    sim.add(a3)
    sim.add(a4)
    sim.add(a5)
    sim.add(a6)
    sim.add(a7)

    # نشعلو السيمولا سيون لمدة محددة
    sim.run(limit=240.0)
