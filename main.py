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

# รายชื่อข้อความสลับไปมา
status_messages = itertools.cycle([
    "By Thong",
    "ระบบนี้อ้ายว่าดี",
    "Online 24/7 🚀"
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
        self.change_status.start()

    @tasks.loop(seconds=10)
    async def change_status(self):
        new_msg = next(status_messages)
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
    print(f'✅ ล็อกอินสำเร็จ: {bot.user.name} | สถานะ: DND')

# --- แก้ไขคำสั่ง /say ให้ตอบสนองเร็วขึ้นและเว้นบรรทัดได้ ---
@bot.tree.command(name="say", description="ส่งข้อความแบบเว้นบรรทัดได้ไปยังช่องที่เลือก")
@app_commands.describe(message="ใส่ข้อความ (กด Shift + Enter เพื่อเว้นบรรทัด)")
async def say(interaction: discord.Interaction, message: str):
    # แก้ไขปัญหาบอทไม่ตอบสนองด้วยการ "คิดแป๊บนึงนะ" (Defer)
    # ephemeral=True ทำให้เมนูนี้เห็นแค่คนใช้คำสั่ง
    
    view = discord.ui.View()
    select = discord.ui.ChannelSelect(
        placeholder="เลือกช่องที่ต้องการส่งข้อความ...",
        channel_types=[discord.ChannelType.text]
    )

    async def select_callback(select_interaction: discord.Interaction):
        # บอก Discord ว่ากำลังประมวลผล (ป้องกัน Interaction Failed)
        await select_interaction.response.defer(ephemeral=True)
        
        selected_channel = select.values[0]
        try:
            # ส่งข้อความ (รองรับการเว้นบรรทัดที่พิมพ์มาโดยตรง)
            await selected_channel.send(message)
            
            # ตอบกลับว่าส่งเสร็จแล้ว
            await select_interaction.followup.send(f"✅ ส่งข้อความไปที่ {selected_channel.mention} เรียบร้อย!", ephemeral=True)
        except Exception as e:
            await select_interaction.followup.send(f"❌ เกิดข้อผิดพลาด: {e}", ephemeral=True)

    select.callback = select_callback
    view.add_item(select)

    await interaction.response.send_message("📌 กรุณาเลือกช่องที่จะให้บอทส่งข้อความ:", view=view, ephemeral=True)

bot.run(TOKEN)