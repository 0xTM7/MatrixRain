#!/usr/bin/env python3

import sys
import random
import time
import os
import signal

Characters = "0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZ@#$%&*<>[]{}|~^"

Reset = "\033[0m"
Bold = "\033[1m"
Dim = "\033[2m"
White = "\033[97m"
Colors = {
    "Red": "\033[31m",
    "Green": "\033[32m",
    "White": "\033[37m",
}


def GetTerminalSize():
    Size = os.get_terminal_size()
    return Size.lines, Size.columns


def MoveTo(Row, Col):
    sys.stdout.write(f"\033[{Row + 1};{Col + 1}H")


def ClearScreen():
    sys.stdout.write("\033[2J")


def HideCursor():
    sys.stdout.write("\033[?25l")


def ShowCursor():
    sys.stdout.write("\033[?25h")


def WriteChar(Row, Col, Ch, AnsiStyle):
    MoveTo(Row, Col)
    sys.stdout.write(AnsiStyle + Ch + Reset)


class Drop:
    def __init__(self, X, Height):
        self.X = X
        self.Height = Height
        self.Reset()

    def Reset(self):
        self.Y = random.randint(-30, 0)
        self.Speed = random.uniform(0.04, 0.18)
        self.Length = random.randint(5, 25)
        self.Chars = [random.choice(Characters) for _ in range(self.Length)]
        self.Timer = 0
        self.Active = True
        self.Color = random.choice(["Red", "Green", "White"])
        self.PrevTail = -1

    def Update(self, Dt):
        self.Timer += Dt
        if self.Timer >= self.Speed:
            self.Timer = 0
            self.PrevTail = int(self.Y) - self.Length
            self.Y += 1
            if random.random() < 0.15:
                Idx = random.randint(0, self.Length - 1)
                self.Chars[Idx] = random.choice(Characters)
            if self.Y - self.Length > self.Height:
                self.Active = False

    def Draw(self, Height):
        BaseColor = Colors[self.Color]
        Y = int(self.Y)

        if 0 <= self.PrevTail < Height:
            WriteChar(self.PrevTail, self.X, " ", Reset)

        for i, Ch in enumerate(self.Chars):
            Row = Y - i
            if 0 <= Row < Height:
                if i == 0:
                    WriteChar(Row, self.X, Ch, Bold + White)
                elif i < 3:
                    WriteChar(Row, self.X, Ch, Bold + BaseColor)
                elif i > self.Length - 4:
                    WriteChar(Row, self.X, Ch, Dim + BaseColor)
                else:
                    WriteChar(Row, self.X, Ch, BaseColor)


def Main():
    HideCursor()
    ClearScreen()

    Height, Width = GetTerminalSize()
    Width -= 1

    Drops = [Drop(X, Height) for X in range(Width)]
    for D in Drops:
        D.Y = random.randint(-Height, -1)

    PrevTime = time.time()
    ResizeTimer = 0.0

    def OnExit(Sig, Frame):
        ShowCursor()
        MoveTo(Height - 1, 0)
        sys.stdout.write(Reset + "\n")
        sys.stdout.flush()
        sys.exit(0)

    signal.signal(signal.SIGINT, OnExit)
    signal.signal(signal.SIGTERM, OnExit)

    while True:
        Now = time.time()
        Dt = Now - PrevTime
        PrevTime = Now

        ResizeTimer += Dt
        if ResizeTimer >= 1.0:
            ResizeTimer = 0.0
            NewH, NewW = GetTerminalSize()
            NewW -= 1
            if NewH != Height or NewW != Width:
                Height, Width = NewH, NewW
                Drops = [Drop(X, Height) for X in range(Width)]
                ClearScreen()

        for D in Drops:
            D.Update(Dt)
            D.Draw(Height)
            if not D.Active:
                D.Reset()
                D.Y = random.randint(-Height, -2)

        Hint = " Press Ctrl+C to exit "
        MoveTo(Height - 1, max(0, Width - len(Hint)))
        sys.stdout.write(Bold + White + Hint + Reset)

        sys.stdout.flush()
        time.sleep(0.016)


if __name__ == "__main__":
    Main()
