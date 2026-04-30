import discord
from discord import app_commands
from discord.ext import commands, tasks # เพิ่ม tasks เข้ามา
from discord.ui import View, ChannelSelect
import os
from dotenv import load_dotenv
import itertools # ใช้สำหรับสลับข้อความวนไปเรื่อยๆ

load_dotenv()

TOKEN = os.getenv('DISCORD_TOKEN')
MY_SERVER_ID = int(os.getenv('SERVER_ID'))

# --- รายชื่อข้อความที่อยากให้สลับไปมา ---
status_messages = itertools.cycle([
    "กำลังดูแลเซิร์ฟเวอร์ 🛡️",
    "พิมพ์ /say เพื่อส่งข้อความ 📩",
    "ออนไลน์ 24 ชั่วโมงบน Railway 🚀",
    "ยินดีที่ได้รู้จักทุกคน! ✨"
])

class MyBot(commands.Bot):
    def __init__(self):
        intents = discord.Intents.default()
        intents.message_content = True
        super().__init__(command_prefix="!", intents=intents)

    async def setup_hook(self):
        guild = discord.Object(id=MY_SERVER_ID)
        self.tree.copy_global_to(guild=guild)
        await self.tree.sync(guild=guild)
        # เริ่มต้นการทำงานของ Loop สลับสถานะ
        self.change_status.start()

    # --- สร้างระบบ Loop สลับข้อความทุกๆ 10 วินาที ---
    @tasks.loop(seconds=10) 
    async def change_status(self):
        new_status = next(status_messages)
        # ตั้งค่าสถานะเป็น "กำลังเล่น (Playing)"
        await self.change_presence(activity=discord.Game(name=new_status))

    @change_status.before_loop
    async def before_change_status(self):
        await self.wait_until_ready()

bot = MyBot()

@bot.event
async def on_ready():
    print(f'Logged in as {bot.user.name}')

# ... โค้ดคำสั่ง /say เดิมของคุณ ...
@bot.tree.command(name="say", description="ส่งข้อความไปยังช่องที่เลือก")
@app_commands.describe(message="ข้อความที่จะส่ง")
async def say(interaction: discord.Interaction, message: str):
    # (ใช้โค้ดเดิมของคุณได้เลย)
    pass

bot.run(TOKEN)