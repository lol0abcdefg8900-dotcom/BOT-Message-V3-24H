import discord
from discord import app_commands
from discord.ext import commands
from discord.ui import View, ChannelSelect
import os

# ==========================================
# 1. การตั้งค่าพื้นฐานและดึงค่าจาก Environment
# ==========================================
TOKEN = os.getenv('DISCORD_TOKEN')
MY_SERVER_ID = int(os.getenv('SERVER_ID'))
WELCOME_CHANNEL_ID = os.getenv('WELCOME_CHANNEL_ID') # ID ห้องต้อนรับ

class MyBot(commands.Bot):
    def __init__(self):
        intents = discord.Intents.default()
        intents.message_content = True  # สำหรับระบบข้อความ
        intents.members = True          # สำหรับระบบต้อนรับ (สำคัญมาก!)
        super().__init__(command_prefix="!", intents=intents)

    async def setup_hook(self):
        # ซิงค์ Slash Command ไปยังเซิร์ฟเวอร์ที่กำหนด
        guild = discord.Object(id=MY_SERVER_ID)
        self.tree.copy_global_to(guild=guild)
        await self.tree.sync(guild=guild)

bot = MyBot()

@bot.event
async def on_ready():
    print(f'--- บอทออนไลน์แล้ว ---')
    print(f'ชื่อบอท: {bot.user.name}')
    print(f'ระบบที่พร้อมใช้งาน: บอทข้อความ, บอทต้อนรับ')
    print(f'----------------------')

# ==========================================
# 2. ส่วนของระบบข้อความ (Channel Selector & /say)
# ==========================================

class ChannelSelector(View):
    def __init__(self, message_to_send: str):
        super().__init__(timeout=60)
        self.message_to_send = message_to_send

    @discord.ui.select(
        cls=ChannelSelect, 
        placeholder="เลือกช่องที่ต้องการส่งข้อความ...", 
        min_values=1, 
        max_values=25,
        channel_types=[discord.ChannelType.text]
    )
    async def select_callback(self, interaction: discord.Interaction, select: ChannelSelect):
        await interaction.response.edit_message(content="⌛ กำลังดำเนินการ...", view=None)
        sent_count = 0
        for partial_channel in select.values:
            channel = interaction.guild.get_channel(partial_channel.id)
            if channel:
                try:
                    await channel.send(self.message_to_send)
                    sent_count += 1
                except: pass
        await interaction.followup.send(f"✅ ส่งสำเร็จ {sent_count} ช่อง", ephemeral=True)

@bot.tree.command(name="say", description="ส่งข้อความไปยังช่องที่เลือก")
@app_commands.describe(message="ข้อความที่จะส่ง")
async def say(interaction: discord.Interaction, message: str):
    view = ChannelSelector(message_to_send=message)
    await interaction.response.send_message(f"📩 เตรียมส่ง: {message}", view=view, ephemeral=True)

# ==========================================
# 3. ส่วนของระบบยินดีต้อนรับ (Welcome System)
# ==========================================

@bot.event
async def on_member_join(member):
    # ตรวจสอบว่าตั้งค่า ID ห้องต้อนรับไว้หรือไม่
    if WELCOME_CHANNEL_ID:
        channel = bot.get_channel(int(WELCOME_CHANNEL_ID))
        if channel:
            # สร้างข้อความต้อนรับแบบสวยๆ (Embed)
            embed = discord.Embed(
                title="✨ ยินดีต้อนรับสมาชิกใหม่!",
                description=f"สวัสดีคุณ {member.mention} ยินดีต้อนรับเข้าสู่เซิร์ฟเวอร์ของเราครับ!",
                color=discord.Color.blue()
            )
            embed.set_thumbnail(url=member.display_avatar.url)
            embed.set_footer(text=f"สมาชิกคนที่ {len(member.guild.members)}")
            
            await channel.send(embed=embed)

# ==========================================
# 4. สั่งรันบอท
# ==========================================
bot.run(TOKEN)