# main.py
import os
import sys
import threading
from flask import Flask
import discord
from discord.ext import commands
from adventure_ui import AdventureHomeView

# 1. Flask 서버 설정 (Render Health Check용)
app = Flask(__name__)

@app.route('/')
def home():
    return "OK", 200

def run_flask():
    port = int(os.environ.get("PORT", 10000))
    app.run(host='0.0.0.0', port=port, debug=False, use_reloader=False)

# 2. 디스코드 봇 설정
intents = discord.Intents.default()
intents.message_content = True

bot = commands.Bot(command_prefix="!", intents=intents)

# 3. 유저별 다마고치 고양이 데이터 저장소 (메모리 DB)
user_cats = {}

@bot.event
async def on_ready():
    print(f"Logged in as {bot.user} (ID: {bot.user.id})")
    try:
        synced = await bot.tree.sync()
        print(f"✅ {len(synced)}개의 슬래시 명령어 동기화 완료!")
    except Exception as e:
        print(f"❌ 명령어 동기화 실패: {e}")
    print("====== 🤖 다마고치 고양이 봇 준비 완료! ======")

# ---------------------------------------------------------
# 1️⃣ /입양 명령어
# ---------------------------------------------------------
@bot.tree.command(name="입양", description="나만의 아기 고양이를 입양합니다!")
async def adopt_cat(interaction: discord.Interaction, name: str):
    user_id = interaction.user.id
    
    if user_id in user_cats:
        await interaction.response.send_message(
            f"❌ 이미 입양한 고양이 **'{user_cats[user_id]['name']}'**이(가) 있습니다! `/고양이` 명령어로 확인해보세요.",
            ephemeral=True
        )
        return

    new_cat = {
        "name": name,
        "level": 1,
        "hp": 50,
        "max_hp": 50,
        "atk": 10,
        "exp": 0,
        "gold": 100,
        "stage": 1
    }
    user_cats[user_id] = new_cat

    embed = discord.Embed(
        title="🎉 축하합니다! 새로운 가족을 입양했습니다!",
        description=f"🐾 이름: **{name}**\n"
                    f"❤️ 체력: 50/50 | ⚔️ 공격력: 10\n"
                    f"💰 지원금: 100 Gold 획득!\n\n"
                    f"이제 `/모험`을 통해 **{name}**와(과) 함께 정글을 탐험해보세요!",
        color=discord.Color.gold()
    )
    embed.set_thumbnail(url="https://images.unsplash.com/photo-1514888286974-6c03e2ca1dba?q=80&w=1000")
    await interaction.response.send_message(embed=embed)

# ---------------------------------------------------------
# 2️⃣ /고양이 명령어
# ---------------------------------------------------------
@bot.tree.command(name="고양이", description="내 고양이의 상태와 능력치를 확인합니다.")
async def my_cat_info(interaction: discord.Interaction):
    user_id = interaction.user.id
    
    if user_id not in user_cats:
        await interaction.response.send_message(
            "❌ 아직 입양한 고양이가 없습니다! 먼저 `/입양 [고양이이름]` 명령어로 고양이를 입양해주세요.",
            ephemeral=True
        )
        return

    cat = user_cats[user_id]
    req_exp = cat['level'] * 100

    embed = discord.Embed(
        title=f"🐾 {cat['name']}의 다마고치 상태창",
        description=f"**{interaction.user.display_name}** 집사님의 귀여운 고양이입니다.",
        color=discord.Color.blue()
    )
    embed.add_field(name="레벨", value=f"Lv.{cat['level']}", inline=True)
    embed.add_field(name="현재 스테이지", value=f"🚩 Stage 1-{cat['stage']}", inline=True)
    embed.add_field(name="경험치 (EXP)", value=f"{cat['exp']} / {req_exp}", inline=True)
    embed.add_field(name="체력 (HP)", value=f"❤️ {cat['hp']} / {cat['max_hp']}", inline=True)
    embed.add_field(name="공격력", value=f"⚔️ {cat['atk']}", inline=True)
    embed.add_field(name="보유 골드", value=f"💰 {cat['gold']} Gold", inline=True)
    embed.set_thumbnail(url="https://images.unsplash.com/photo-1514888286974-6c03e2ca1dba?q=80&w=1000")

    await interaction.response.send_message(embed=embed)

# ---------------------------------------------------------
# 3️⃣ /버리기 명령어 (고양이 파기/초기화)
# ---------------------------------------------------------
@bot.tree.command(name="버리기", description="현재 키우고 있는 고양이를 보내주고 키우기를 초기화합니다.")
async def abandon_cat(interaction: discord.Interaction):
    user_id = interaction.user.id
    
    if user_id not in user_cats:
        await interaction.response.send_message(
            "❌ 버릴 고양이가 없습니다! 먼저 `/입양`으로 고양이를 입양하세요.",
            ephemeral=True
        )
        return

    cat_name = user_cats[user_id]['name']
    del user_cats[user_id]

    embed = discord.Embed(
        title="💔 고양이와 이별했습니다...",
        description=f"**{cat_name}**이(가) 먼 곳으로 떠났습니다.\n이제 `/입양 [새이름]` 명령어로 새로운 고양이를 입양하실 수 있습니다.",
        color=discord.Color.red()
    )
    await interaction.response.send_message(embed=embed)

# ---------------------------------------------------------
# 4️⃣ /모험 명령어
# ---------------------------------------------------------
@bot.tree.command(name="모험", description="입양한 고양이와 함께 정글 모험을 떠납니다!")
async def adventure_slash(interaction: discord.Interaction):
    user_id = interaction.user.id
    
    if user_id not in user_cats:
        await interaction.response.send_message(
            "❌ 모험을 떠날 고양이가 없습니다! 먼저 `/입양 [고양이이름]` 명령어로 입양해주세요.",
            ephemeral=True
        )
        return

    cat_data = user_cats[user_id]
    view = AdventureHomeView(author=interaction.user, user_id=user_id, cat_data=cat_data)
    
    embed = discord.Embed(
        title=f"🐾 {cat_data['name']}의 정글 모험 준비",
        description=f"현재 최고 스테이지: **Stage 1-{cat_data['stage']}**\n울창한 정글 속으로 모험을 떠날 준비가 되셨나요?",
        color=discord.Color.green()
    )
    embed.set_image(url="https://images.unsplash.com/photo-1448375240586-882707db888b?q=80&w=1000")
    
    await interaction.response.send_message(embed=embed, view=view)

# ---------------------------------------------------------
# 5️⃣ 메인 실행부
# ---------------------------------------------------------
if __name__ == "__main__":
    flask_thread = threading.Thread(target=run_flask, daemon=True)
    flask_thread.start()

    BOT_TOKEN = os.environ.get("BOT_TOKEN")
    if not BOT_TOKEN:
        print("❌ [Fatal Error] BOT_TOKEN 환경 변수가 설정되어 있지 않습니다!")
        sys.exit(1)
    
    print("🚀 디스코드 봇에 연결을 시도합니다...")
    bot.run(BOT_TOKEN)