import discord
from discord import app_commands
from discord.ext import commands, tasks
import os
from dotenv import load_dotenv
import itertools

# โหลดค่าจากไฟล์ .env
load_dotenv()

TOKEN = os.getenv('DISCORD_TOKEN')
MY_SERVER_ID = int(os.getenv('SERVER_ID'))

# รายชื่อข้อความที่จะให้สลับไปมา (แก้ไขข้อความในนี้ได้เลย)
status_messages = itertools.cycle([
    "ระบบต่างๆ By Yhong",
    "ถ้าคุณชอบบอทนี้เราคือทีมเดียวกัน Thong 888",
    "Online 24/7 🚀"
])

class MyBot(commands.Bot):
    def __init__(self):
        # ตั้งค่า Intents พื้นฐาน
        intents = discord.Intents.default()
        intents.message_content = True
        super().__init__(command_prefix="!", intents=intents)

    async def setup_hook(self):
        # Sync คำสั่ง Slash Command ไปยังเซิร์ฟเวอร์ที่กำหนด
        guild = discord.Object(id=MY_SERVER_ID)
        self.tree.copy_global_to(guild=guild)
        await self.tree.sync(guild=guild)
        
        # เริ่มทำงาน Loop สลับข้อความสถานะ
        self.change_status.start()

    # ระบบ Loop สลับข้อความทุกๆ 10 วินาที
    @tasks.loop(seconds=10)
    async def change_status(self):
        new_msg = next(status_messages)
        # เปลี่ยนสถานะ: จุดสีแดง (dnd) และ ข้อความ (Game)
        await self.change_presence(
            status=discord.Status.dnd, 
            activity=discord.Game(name=new_msg)
        )

    @change_status.before_loop
    async def before_change_status(self):
        await self.wait_until_ready()

bot = MyBot()

@bot.event
async def on_ready():
    print(f'✅ ล็อกอินสำเร็จ: {bot.user.name}')
    print(f'🔴 สถานะถูกตั้งค่าเป็น: ห้ามรบกวน (DND)')

# คำสั่ง /say
@bot.tree.command(name="say", description="ส่งข้อความไปยังช่องที่เลือก")
@app_commands.describe(message="ข้อความที่จะส่ง")
async def say(interaction: discord.Interaction, message: str):
    # สร้างเมนูเลือกช่อง (Channel Select)
    select = ChannelSelect(
        placeholder="เลือกช่องที่ต้องการส่งข้อความ...",
        channel_types=[discord.ChannelType.text]
    )

    async def select_callback(select_interaction: discord.Interaction):
        selected_channel = select.values[0]
        try:
            # ส่งข้อความไปยังช่องที่เลือก
            await selected_channel.send(message)
            await select_interaction.response.send_message(f"✅ ส่งข้อความไปที่ {selected_channel.mention} เรียบร้อย!", ephemeral=True)
        except Exception as e:
            await select_interaction.response.send_message(f"❌ เกิดข้อผิดพลาด: {e}", ephemeral=True)

    select.callback = select_callback
    view = discord.ui.View()
    view.add_item(select)

    await interaction.response.send_message("กรุณาเลือกช่องด้านล่าง:", view=view, ephemeral=True)

# รันบอท
bot.run(TOKEN)