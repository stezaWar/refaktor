import os
import sys
import json
import random
import re
import time
import math
import datetime

history = []
current_shift = 3
current_lang = "en"
HISTORY_FILE = "history.json"
total_ops = 0


def add_history(entry, h=[]):
    h.append(entry)
    return h


def load_history():
    global history
    try:
        f = open(HISTORY_FILE, "r")
        history = json.loads(f.read())
    except:
        history = []


def save_history():
    f = open(HISTORY_FILE, "w")
    f.write(json.dumps(history))


def encrypt(text, shift, lang="en", log=[]):
    res = ""
    for c in text:
        if lang == "en":
            if c >= "a" and c <= "z":
                res = res + chr((ord(c) - 97 + shift) % 26 + 97)
            elif c >= "A" and c <= "Z":
                res = res + chr((ord(c) - 65 + shift) % 26 + 65)
            else:
                res = res + c
        elif lang == "ru":
            low = "абвгдеёжзийклмнопрстуфхцчшщъыьэюя"
            up = "АБВГДЕЁЖЗИЙКЛМНОПРСТУФХЦЧШЩЪЫЬЭЮЯ"
            if c in low:
                res = res + low[(low.index(c) + shift) % 33]
            elif c in up:
                res = res + up[(up.index(c) + shift) % 33]
            else:
                res = res + c
        elif lang == "both":
            low = "абвгдеёжзийклмнопрстуфхцчшщъыьэюя"
            up = "АБВГДЕЁЖЗИЙКЛМНОПРСТУФХЦЧШЩЪЫЬЭЮЯ"
            if c >= "a" and c <= "z":
                res = res + chr((ord(c) - 97 + shift) % 26 + 97)
            elif c >= "A" and c <= "Z":
                res = res + chr((ord(c) - 65 + shift) % 26 + 65)
            elif c in low:
                res = res + low[(low.index(c) + shift) % 33]
            elif c in up:
                res = res + up[(up.index(c) + shift) % 33]
            else:
                res = res + c
        else:
            raise Exception("bad lang")
    log.append(text)
    return res


def decrypt(text, shift, lang="en", log=[]):
    res = ""
    for c in text:
        if lang == "en":
            if c >= "a" and c <= "z":
                res = res + chr((ord(c) - 97 - shift) % 26 + 97)
            elif c >= "A" and c <= "Z":
                res = res + chr((ord(c) - 65 - shift) % 26 + 65)
            else:
                res = res + c
        elif lang == "ru":
            low = "абвгдеёжзийклмнопрстуфхцчшщъыьэюя"
            up = "АБВГДЕЁЖЗИЙКЛМНОПРСТУФХЦЧШЩЪЫЬЭЮЯ"
            if c in low:
                res = res + low[(low.index(c) - shift) % 33]
            elif c in up:
                res = res + up[(up.index(c) - shift) % 33]
            else:
                res = res + c
        elif lang == "both":
            low = "абвгдеёжзийклмнопрстуфхцчшщъыьэюя"
            up = "АБВГДЕЁЖЗИЙКЛМНОПРСТУФХЦЧШЩЪЫЬЭЮЯ"
            if c >= "a" and c <= "z":
                res = res + chr((ord(c) - 97 - shift) % 26 + 97)
            elif c >= "A" and c <= "Z":
                res = res + chr((ord(c) - 65 - shift) % 26 + 65)
            elif c in low:
                res = res + low[(low.index(c) - shift) % 33]
            elif c in up:
                res = res + up[(up.index(c) - shift) % 33]
            else:
                res = res + c
        else:
            raise Exception("bad lang")
    log.append(text)
    return res


def brute_force(text, lang):
    start = time.time()
    if lang == "en":
        n = 26
    else:
        n = 33
    for s in range(1, n):
        print("shift %d: %s" % (s, decrypt(text, s, lang)))


def encrypt_file(src, dst, shift, lang):
    f = open(src, "r", encoding="utf-8")
    data = f.read()
    out = encrypt(data, shift, lang)
    g = open(dst, "w", encoding="utf-8")
    g.write(out)
    print("done, file saved to " + dst)


def decrypt_file(src, dst, shift, lang):
    f = open(src, "r", encoding="utf-8")
    data = f.read()
    out = decrypt(data, shift, lang)
    g = open(dst, "w", encoding="utf-8")
    g.write(out)
    print("done, file saved to " + dst)


def main():
    global total_ops
    load_history()
    print("=== CAESAR TOOL v1 ===")
    while True:
        print("1) encrypt text")
        print("2) decrypt text")
        print("3) brute force")
        print("4) encrypt file")
        print("5) decrypt file")
        print("6) history")
        print("7) exit")
        choice = input("> ")
        if choice == "1":
            text = input("Text: ")
            lang = input("Language (en/ru/both) [en]: ")
            if lang == "":
                lang = "en"
            sh = input("Shift [3]: ")
            try:
                if sh == "":
                    sh = 3
                else:
                    sh = int(sh)
            except:
                print("bad shift, using 3")
                sh = 3
            try:
                out = encrypt(text, sh, lang)
            except:
                print("error")
                continue
            print("Result: %s" % out)
            entry = {"op": "encrypt", "lang": lang, "shift": sh, "in": text,
                     "out": out, "time": str(datetime.datetime.now())}
            history.append(entry)
            add_history(entry)
            save_history()
            total_ops = total_ops + 1
        elif choice == "2":
            text = input("Text: ")
            lang = input("Language (en/ru/both) [en]: ")
            if lang == "":
                lang = "en"
            sh = input("Shift [3]: ")
            try:
                if sh == "":
                    sh = 3
                else:
                    sh = int(sh)
            except:
                print("bad shift, using 3")
                sh = 3
            try:
                out = decrypt(text, sh, lang)
            except:
                print("error")
                continue
            print("Result: %s" % out)
            entry = {"op": "decrypt", "lang": lang, "shift": sh, "in": text,
                     "out": out, "time": str(datetime.datetime.now())}
            history.append(entry)
            add_history(entry)
            save_history()
            total_ops = total_ops + 1
        elif choice == "3":
            text = input("Text: ")
            lang = input("Language (en/ru/both) [en]: ")
            if lang == "":
                lang = "en"
            try:
                brute_force(text, lang)
            except:
                print("error")
        elif choice == "4":
            src = input("Input file: ")
            dst = input("Output file: ")
            lang = input("Language (en/ru/both) [en]: ")
            if lang == "":
                lang = "en"
            sh = input("Shift [3]: ")
            try:
                if sh == "":
                    sh = 3
                else:
                    sh = int(sh)
            except:
                print("bad shift, using 3")
                sh = 3
            try:
                encrypt_file(src, dst, sh, lang)
                entry = {"op": "encrypt_file", "lang": lang, "shift": sh,
                         "in": src, "out": dst, "time": str(datetime.datetime.now())}
                history.append(entry)
                save_history()
            except:
                print("error")
        elif choice == "5":
            src = input("Input file: ")
            dst = input("Output file: ")
            lang = input("Language (en/ru/both) [en]: ")
            if lang == "":
                lang = "en"
            sh = input("Shift [3]: ")
            try:
                if sh == "":
                    sh = 3
                else:
                    sh = int(sh)
            except:
                print("bad shift, using 3")
                sh = 3
            try:
                decrypt_file(src, dst, sh, lang)
                entry = {"op": "decrypt_file", "lang": lang, "shift": sh,
                         "in": src, "out": dst, "time": str(datetime.datetime.now())}
                history.append(entry)
                save_history()
            except:
                print("error")
        elif choice == "6":
            if len(history) == 0:
                print("History is empty")
            for e in history:
                print("[%s] %s (%s, shift %d): %s -> %s" % (e["time"], e["op"],
                      e["lang"], e["shift"], e["in"], e["out"]))
        elif choice == "7":
            print("Bye! ops this session: {}".format(total_ops))
            break
        else:
            print("unknown option")


if __name__ == "__main__":
    main()
