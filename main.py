import discord
from cubescrambler import scrambler333
import os
import webserver
from dotenv import load_dotenv
from discord import app_commands
import datetime
from google import genai


from google.genai import types
from PIL import Image
from io import BytesIO


# ======== CẤU HÌNH TOKEN ========

load_dotenv()
BOT_TOKEN = os.getenv("DISCORD_TOKEN")
GEMINI_CHAT_API_KEY = os.getenv("GEMINI_CHAT_API_KEY")
GEMINI_IMAGE_API_KEY = os.getenv("GEMINI_IMAGE_API_KEY")

geminiChatAI = genai.Client(api_key=GEMINI_CHAT_API_KEY)
geminiImageAI = genai.Client(api_key=GEMINI_IMAGE_API_KEY)

# ======== KHỞI TẠO BOT ========
class MyClient(discord.Client):
    def __init__(self):
        super().__init__(intents=discord.Intents.default())
        self.tree = app_commands.CommandTree(self)

    async def on_ready(self):
        await self.tree.sync()
        print(f"✅ Logged in as {self.user} (ID: {self.user.id})")
        activity = discord.Game(name="Balatro 🃏")  # Tên trò chơi có thể thay đổi
        await self.change_presence(status=discord.Status.do_not_disturb, activity=activity)
  # Cập nhật trạng thái 


client = MyClient()


# ====== hàm chức năng ======
def split_text(text, max_length=1000):
    if len(text) <= max_length:
        return [text]

    result = []
    current_pos = 0

    while current_pos < len(text):
        # Tìm vị trí tối đa có thể cắt
        end_pos = min(current_pos + max_length, len(text))

        # Nếu đã đến cuối văn bản, thêm phần còn lại vào kết quả
        if end_pos == len(text):
            result.append(text[current_pos:].strip())
            break

        # Tìm dấu câu gần nhất trước hoặc tại end_pos
        last_punctuation = current_pos
        for i in range(current_pos, end_pos + 1):
            if i < len(text) and text[i] in '.!?':
                last_punctuation = i + 1  # Bao gồm cả dấu câu

        # Nếu không tìm thấy dấu câu, thử tìm khoảng trắng gần nhất
        if last_punctuation == current_pos:
            for i in range(end_pos, current_pos - 1, -1):
                if i < len(text) and text[i] == ' ':
                    last_punctuation = i + 1
                    break

        # Nếu vẫn không tìm thấy, cắt tại max_length
        if last_punctuation == current_pos:
            last_punctuation = end_pos

        # Thêm đoạn đã cắt vào kết quả
        result.append(text[current_pos:last_punctuation].strip())
        current_pos = last_punctuation

    return result

# ========= /help ==========
@client.tree.command(name="help", description="Display all available commands")
async def help_command(interaction: discord.Interaction): # Đổi tên hàm để tránh trùng với keyword 'help'
    embed = discord.Embed(
        title="📜 Bot Commands",
        description="Here are all the commands you can use with this bot!",
        color=discord.Color.green()
    )
    for command in client.tree.get_commands():
        embed.add_field(name=f"/{command.name}", value=command.description or "No description", inline=False)

    embed.set_footer(text=f"Yêu cầu bởi: {interaction.user.display_name}", icon_url=interaction.user.avatar.url if interaction.user.avatar else interaction.user.default_avatar.url)
    await interaction.response.send_message(embed=embed)


# ======== LỆNH /hi ========
@client.tree.command(name="hi", description="Say hi to the bot")
async def hi(interaction: discord.Interaction):
    await interaction.response.send_message(f"Trào {interaction.user.mention}! 👋")

# ======== LỆNH /time ========
@client.tree.command(name="time", description="Get the current time")
async def time(interaction: discord.Interaction):
    now = datetime.datetime.now()
    await interaction.response.send_message(f"🕒 Current time: {now.strftime('%H:%M:%S')}")

# ======== LỆNH /today ========
@client.tree.command(name="today", description="Get today's date")
async def today(interaction: discord.Interaction):
    today = datetime.datetime.now()
    await interaction.response.send_message(f"📅 Today is: {today.strftime('%Y-%m-%d')}")

# /userinfo
@client.tree.command(name="userinfo", description="Get info about a user")
@app_commands.describe(user="Select a user")
async def userinfo_command(interaction: discord.Interaction, user: discord.User = None):
    user = user or interaction.user
    embed = discord.Embed(title=f"Thông tin người dùng: {user.display_name}", color=discord.Color.blue())
    embed.set_thumbnail(url=user.avatar.url if user.avatar else user.default_avatar.url)
    embed.add_field(name="Tên người dùng:", value=user.display_name, inline=True)
    embed.add_field(name="ID:", value=user.id, inline=True)

    embed.add_field(name="🗓️ Tham gia Discord từ:", value=user.created_at.strftime("%Y-%m-%d %H:%M:%S"), inline=False)

    # Thêm footer và timestamp
    embed.set_footer(text=f"Yêu cầu bởi: {interaction.user.display_name}", icon_url=interaction.user.avatar.url if interaction.user.avatar else interaction.user.default_avatar.url)

    await interaction.response.send_message(embed=embed)


# /avatar
@client.tree.command(name="avatar", description="Get the avatar of a user")
@app_commands.describe(user="Select a user")
async def avatar(interaction: discord.Interaction, user: discord.User = None):
    user = user or interaction.user
    avatar_url = user.avatar.url if user.avatar else user.default_avatar.url
    # if isinstance(user, discord.Member) and user.guild_avatar:
    #     avatar_url = user.guild_avatar.url # Có thể uncomment dòng này nếu muốn ưu tiên avatar server

    embed = discord.Embed(title=f"Avatar của {user.display_name}", color=discord.Color.purple())
    embed.set_image(url=avatar_url)

    embed.set_footer(text=f"Yêu cầu bởi: {interaction.user.display_name}", icon_url=interaction.user.avatar.url if interaction.user.avatar else interaction.user.default_avatar.url)

    await interaction.response.send_message(embed=embed)

@client.tree.command(name="ping", description="Check bot latency")
async def ping(interaction: discord.Interaction):
    latency = round(client.latency * 1000)  # ms
    await interaction.response.send_message(f"🏓 Pong! Latency: `{latency}ms`")

start_time = datetime.datetime.now(datetime.timezone.utc)
@client.tree.command(name="uptime", description="Check how long the bot has been running")
async def uptime(interaction: discord.Interaction):
    now = datetime.datetime.now(datetime.timezone.utc)
    delta = now - start_time

    days = delta.days
    hours, remainder = divmod(delta.seconds, 3600)
    minutes, seconds = divmod(remainder, 60)

    uptime_str = []
    if days > 0:
        uptime_str.append(f"{days} ngày")
    if hours > 0:
        uptime_str.append(f"{hours} giờ")
    if minutes > 0:
        uptime_str.append(f"{minutes} phút")
    if not uptime_str or seconds > 0 : # Luôn hiển thị giây nếu không có đơn vị lớn hơn, hoặc nếu có giây
         uptime_str.append(f"{seconds} giây")


    await interaction.response.send_message(
        f"⏱️ Uptime: `{', '.join(uptime_str) or 'Vừa khởi động!'}`"
    )


# ==== rubik scrambler ====
@client.tree.command(name="scramble", description="Generate scramble for 3x3x3 cube")
async def scramble(interaction: discord.Interaction):
    await interaction.response.defer()
    await interaction.followup.send(f"Scramble 3x3: `{scrambler333.get_WCA_scramble()}`")

# === AI ===
@client.tree.command(name="chat", description="Chat with Gemini 2.0 Flash")
@app_commands.describe(message="What are you thinking?")
async def chat(interaction: discord.Interaction, message: str):
    await interaction.response.defer() # defer để tránh timeout

    try:
        response = geminiChatAI.models.generate_content(model="gemini-2.0-flash",contents=message)
        if response and response.text:
            response_text = response.text
            if len(response_text) > 2000:
                chunks = split_text(response_text, 1200)

                # Gửi phần đầu tiên bằng followup
                await interaction.followup.send(chunks[0])

                # Gửi các phần còn lại vào kênhwebserver.keep_alive(client)
client.run(BOT_TOKEN)
                for chunk in chunks[1:]:
                    await interaction.followup.send(chunk)

            else:
                # Gửi tin nhắn ngắn trực tiếp bằng followup
                await interaction.followup.send(response_text)
        else:
            await interaction.followup.send("⚠️ Could not get a valid response from AI.")

    except Exception as e:
        print(f"Lỗi khi xử lý /chat: {e}")
        await interaction.followup.send("⚠️ I am busy, please ask in 1 hour")


# ==== AI Image
@client.tree.command(name="image", description="Create an image from Gemini 2.0 Flash")
@app_commands.describe(prompt="Describe the image you want to create)")
@app_commands.checks.cooldown(1, 10.0)  # Giới hạn 1 lần mỗi 10 giây
async def image(interaction: discord.Interaction, prompt: str):
    await interaction.response.defer()  # Defer vì tạo ảnh mất thời gian

    try:
        # Gọi Gemini API để tạo ảnh
        response = geminiImageAI.models.generate_content(
            model="gemini-2.0-flash-preview-image-generation",
            contents=prompt,
            config=types.GenerateContentConfig(
                response_modalities=['TEXT', 'IMAGE']
            )
        )

        # Xử lý phản hồi
        image_data = None
        text_response = None
        for part in response.candidates[0].content.parts:
            if part.text is not None:
                text_response = part.text
            elif part.inline_data is not None:
                image_data = part.inline_data.data  # Dữ liệu ảnh (bytes hoặc base64)

        if image_data:
            # Chuyển dữ liệu ảnh thành BytesIO để gửi qua Discord
            image_bytes = BytesIO(image_data)
            discord_file = discord.File(image_bytes, filename="generated_image.png")

            # Tạo embed để hiển thị ảnh
            embed = discord.Embed(
                title="🖼️ Ảnh được tạo bởi Gemini 2.0 Flash",
                description=f"**Mô tả**: {prompt}",
                color=discord.Color.purple()
            )
            embed.set_image(url="attachment://generated_image.png")
            embed.set_footer(
                text=f"Yêu cầu bởi: {interaction.user.display_name}",
                icon_url=interaction.user.avatar.url if interaction.user.avatar else interaction.default_avatar.url
            )

            # Gửi ảnh kèm embed
            await interaction.followup.send(embed=embed, file=discord_file)
        else:

            # Nếu không có ảnh, gửi phản hồi văn bản hoặc lỗi
            await interaction.followup.send(
                f"⚠️ Không tạo được ảnh. Phản hồi từ AI: {text_response or 'Không có dữ liệu.'}"
            )

    except Exception as e:
        print(e)
        await interaction.followup.send(
            "⚠️ An error occurred while generating the image. Please try again later or check the description!"
        )




webserver.keep_alive(client)
client.run(BOT_TOKEN)



