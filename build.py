#!/usr/bin/env python3
"""Сборка одного HTML-файла: подставляет mammoth.js в src/template.html.

  python3 build.py            -> dist/docx-to-html.html  (автономный файл, настройки в localStorage)
  python3 build.py --hosted   -> dist/hosted/index.html  (для хостинга-превью: localStorage заменён
                                                          хранилищем в памяти страницы)
"""
import os, sys

ROOT = os.path.dirname(os.path.abspath(__file__))
PLACEHOLDER = "/*MAMMOTH*/"


def read(*p):
    with open(os.path.join(ROOT, *p), encoding="utf-8") as f:
        return f.read()


def write(text, *p):
    path = os.path.join(ROOT, *p)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        f.write(text)
    print("OK", os.path.relpath(path, ROOT), len(text.encode("utf-8")), "байт")


def main():
    tpl, lib = read("src", "template.html"), read("vendor", "mammoth.min.js")
    if PLACEHOLDER not in tpl:
        sys.exit("В шаблоне нет метки " + PLACEHOLDER)
    page = tpl.replace(PLACEHOLDER, lib)
    write(page, "dist", "docx-to-html.html")
    if "--hosted" in sys.argv:
        shim = ("var __store=(function(){var m={};return{getItem:function(k){return k in m?m[k]:null},"
                "setItem:function(k,v){m[k]=String(v)}}})();\n")
        hosted = page.replace("localStorage.", "__store.").replace("<script>", "<script>\n" + shim, 1)
        write(hosted, "dist", "hosted", "index.html")


if __name__ == "__main__":
    main()
