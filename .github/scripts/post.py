#!/usr/bin/env python
#
# Python code which automatically posts Message in a Telegram Group if any new update is found.
# Intended to be run on every push
# USAGE : python3 post.py
# See README for more.
#
# Copyright (C) 2024 PrajjuS <theprajjus@gmail.com>
#
# Credits: Ashwin DS <astroashwin@outlook.com>
#
# This program is free software; you can redistribute it and/or modify
# it under the terms of the GNU General Public License as published by
# the Free Software Foundation;
#
# This program is distributed in the hope that it will be useful,
# but WITHOUT ANY WARRANTY; without even the implied warranty of
# MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the
# GNU General Public License for more details.
#
# You should have received a copy of the GNU General Public License
# along with this program; if not, see <http://www.gnu.org/licenses/>.

import telebot
import os
import json
import datetime
from html import escape
from telebot.types import InlineKeyboardMarkup, InlineKeyboardButton
from time import sleep
from typing import List

# ---------------- MatrixxRevived settings ----------------
ROM_NAME = "MatrixxRevived"
ANDROID_VERSION = "17"
CHANNEL_URL = "https://t.me/YOUR_CHANNEL"          # TODO: your release channel
DEFAULT_SUPPORT_URL = "https://t.me/YOUR_SUPPORT"  # TODO: used when a device has no support_group
ORG_URL = "https://github.com/Project-Matrixx-Revived"
OTA_REPO_URL = "https://github.com/Matrixx-Revived-Devices/android_vendor_MatrixxRevivedOTA"
OTA_BRANCH = "lineage-24.0"
BANNER_PATH = "./assets/banner.jpg"
# ---------------------------------------------------------

# Get configs from workflow secrets
def getConfig(config_name: str):
    return os.getenv(config_name)

BOT_TOKEN = getConfig("BOT_TOKEN")
CHAT_IDS_RAW = getConfig("CHAT_IDS")
if not BOT_TOKEN or not CHAT_IDS_RAW:
    print("BOT_TOKEN and CHAT_IDS secrets must be set.\nExiting...")
    exit(1)
CHAT_IDS = [x for x in CHAT_IDS_RAW.split(" ") if x]

REPOST_MD5 = getConfig("REPOST_MD5")

# Init bot
bot = telebot.TeleBot(BOT_TOKEN, parse_mode="HTML")

# File directories (Vanilla is optional)
jsonDir = {
    "Gapps": ".",
    "Vanilla": "./vanilla"
}
idDir = ".github/scripts"

def list_json_files():
    files = []
    for type, dirName in jsonDir.items():
        if not os.path.isdir(dirName):
            continue
        for name in os.listdir(dirName):
            if name.endswith('.json'):
                files.append({"type": type, "dir": dirName, "file": name})
    return files

# Store IDs in a file to compare
def update(IDs):
    with open(f"{idDir}/file_ids.txt", "w+") as log:
        for ids in IDs:
            log.write(f"{str(ids)}\n")

# Return IDs of all latest files from json files
def get_new_id():
    file_id = []
    for f in list_json_files():
        with open(f"{f['dir']}/{f['file']}", "r") as file:
            data = json.loads(file.read())['response'][0]
            file_id.append(data['md5'])
    return file_id

# Return previous IDs
def get_old_id():
    path = f"{idDir}/file_ids.txt"
    if not os.path.exists(path):
        return []
    with open(path, "r") as log:
        return [ids.strip() for ids in log.readlines() if ids.strip()]

# Remove elements in 2nd list from 1st, helps to find out which device got an update
def get_diff(new_id, old_id):
    return list(set(new_id) - set(old_id))

# Grab needed info using ID of the file
def get_info(ID):
    match = None
    for f in list_json_files():
        with open(f"{f['dir']}/{f['file']}", "r") as file:
            data = json.loads(file.read())['response'][0]
            if data['md5'] == ID:
                match = f
                break
    if match is None:
        print(f"ID not found in repo: {ID}")
        exit(1)
    with open(f"{match['dir']}/{match['file']}") as device_file:
        info = json.loads(device_file.read())['response'][0]
    result = {
        "rom_version": info['version'],
        "device_name": info['device_name'],
        "codename": match['file'].split('.')[0],
        "maintainer": info['maintainer'],
        "support_group": info.get('support_group') or None,
        "datetime": datetime.datetime.utcfromtimestamp(int(info['timestamp'])),
        "build_type": match['type'],
        "size": round(int(info['size']) / 1000000000, 2),
        "md5": info['md5'],
        "download": info['download'],
    }
    print(f"{ROM_NAME} {result['rom_version']} | {result['device_name']} ({result['codename']}) | "
          f"{result['build_type']} | {result['size']}G | {result['md5']}")
    return result

# Prepare function for posting message in channel
def send_post(chat_id, image, caption, button):
    return bot.send_photo(chat_id=chat_id, photo=image, caption=caption, reply_markup=button)

def tg_user_link(name):
    handle = escape(str(name).lstrip('@'))
    return f"<a href='https://t.me/{handle}'>{handle}</a>"

# Prepare message format for channel
def message_content(information):
    e = lambda v: escape(str(v))
    codename = e(information['codename'])
    changelog_url = f"{OTA_REPO_URL}/blob/{OTA_BRANCH}/changelogs/{information['codename']}.txt"
    msg = ""
    msg += f"<b>{ROM_NAME} OFFICIAL - A{ANDROID_VERSION}</b> <b>(</b><code>{e(information['rom_version'])}</code><b>)</b>\n\n"
    msg += f"<b>Device:</b> <code>{e(information['device_name'])} ({codename})</code>\n"
    if isinstance(information['maintainer'], List):
        msg += "<b>Maintainers:</b> " + " | ".join(tg_user_link(x) for x in information['maintainer']) + "\n"
    else:
        msg += f"<b>Maintainer:</b> {tg_user_link(information['maintainer'])}\n"
    msg += f"<b>Build Date:</b> <code>{e(information['datetime'])} UTC</code>\n"
    msg += f"<b>Build Type:</b> <code>{e(information['build_type'])}</code>\n"
    msg += f"<b>Size:</b> <code>{e(information['size'])}G</code>\n"
    msg += f"<b>MD5:</b> <code>{e(information['md5'])}</code>\n\n"
    msg += f"<b>Changelog:</b> <a href='{changelog_url}'>Device</a> <b>|</b> <a href='{ORG_URL}'>Source</a>\n"
    msg += f"\n#{codename} #{ROM_NAME} #Android{ANDROID_VERSION}"
    return msg

# Prepare buttons for message
def button(information):
    support = information['support_group'] or DEFAULT_SUPPORT_URL
    buttons = InlineKeyboardMarkup()
    buttons.row_width = 2
    buttons.add(
        InlineKeyboardButton(text="Channel", url=CHANNEL_URL),
        InlineKeyboardButton(text="Support", url=support),
        InlineKeyboardButton(text="Download", url=information['download']),
    )
    return buttons

def post_all(info):
    for CHAT_ID in CHAT_IDS:
        with open(BANNER_PATH, "rb") as image:
            send_post(CHAT_ID, image, message_content(info), button(info))

# Send updates to channel and commit changes in repo
def tg_message():
    if REPOST_MD5:
        post_all(get_info(REPOST_MD5))
        return
    diff = get_diff(get_new_id(), get_old_id())
    if not diff:
        print("All are Updated\nNothing to do\nExiting...")
        return
    print(f"IDs Changed:\n{diff}\n\n")
    commit_description = "Data for following device(s) were changed:\n"
    for device_id in diff:
        info = get_info(device_id)
        post_all(info)
        commit_description += f"- {info['device_name']} ({info['codename']})\n"
        sleep(5)
    update(get_new_id())
    with open("commit_mesg.txt", "w+") as f:
        f.write(f"{ROM_NAME}: Update new IDs and push OTA [BOT]\n\n{commit_description}")


# Final stuffs
tg_message()
print("Successful")
