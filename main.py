import discord, os, json, random, asyncio
from discord.ext import commands
from discord import app_commands

intents = discord.Intents.all()
bot = commands.Bot(command_prefix="!", intents=intents)
TOKEN = os.getenv("TOKEN")

def load():
    try:
        with open("data.json") as f: return json.load(f)
    except: return {}
def save(d):
    with open("data.json","w") as f: json.dump(d,f)
def get_user(uid):
    d=load(); uid=str(uid)
    if uid not in d: d[uid]={"balance":0,"xp":0,"level":1,"warns":[]}
    save(d); return d[uid]

@bot.tree.command(name="ping", description="سرعة البوت")
async def ping(i:discord.Interaction): await i.response.send_message(f"🏓 {round(bot.latency*1000)}ms")

@bot.tree.command(name="role", description="اعطاء رتبة")
@app_commands.choices(action=[app_commands.Choice(name="اعطاء", value="add"), app_commands.Choice(name="ازالة", value="remove")])
async def role(i:discord.Interaction, member:discord.Member, role:discord.Role, action:str):
    if action=="add": await member.add_roles(role); await i.response.send_message(f"تم اعطاء {role.mention} ✅")
    else: await member.remove_roles(role); await i.response.send_message(f"تمت الازالة ❌")

@bot.tree.command(name="kick", description="طرد")
async def kick(i:discord.Interaction, member:discord.Member): await member.kick(); await i.response.send_message(f"تم طرد {member.mention}")
@bot.tree.command(name="ban", description="حظر")
async def ban(i:discord.Interaction, member:discord.Member): await member.ban(); await i.response.send_message(f"تم حظر {member.mention}")
@bot.tree.command(name="clear", description="مسح")
async def clear(i:discord.Interaction, amount:int):
    await i.response.defer(ephemeral=True); await i.channel.purge(limit=amount); await i.followup.send("تم المسح ✅", ephemeral=True)

@bot.tree.command(name="balance", description="رصيدك")
async def balance(i:discord.Interaction):
    u=get_user(i.user.id); await i.response.send_message(f"💰 رصيدك: {u['balance']}")
@bot.tree.command(name="daily", description="يومية")
async def daily(i:discord.Interaction):
    u=get_user(i.user.id); u["balance"]+=100; d=load(); d[str(i.user.id)]=u; save(d); await i.response.send_message("حصلت على 100 🎁")
@bot.tree.command(name="rank", description="لفل")
async def rank(i:discord.Interaction):
    u=get_user(i.user.id); await i.response.send_message(f"لفل: {u['level']} | XP: {u['xp']}")

@bot.event
async def on_message(msg):
    if msg.author.bot or not msg.guild: return
    u=get_user(msg.author.id); u["xp"]+=5; d=load(); d[str(msg.author.id)]=u; save(d)
    await bot.process_commands(msg)

class ApplyModal(discord.ui.Modal, title="تقديم الادارة"):
    name = discord.ui.TextInput(label="اسمك وعمرك؟")
    why = discord.ui.TextInput(label="ليش تبي تصير اداري؟", style=discord.TextStyle.paragraph)
    async def on_submit(self, interaction: discord.Interaction):
        await interaction.response.send_message("تم ارسال تقديمك ✅", ephemeral=True)
        await interaction.channel.send(f"تقديم جديد من {interaction.user.mention} | الاسم: {self.name.value} | السبب: {self.why.value}")

@bot.tree.command(name="تقديم", description="تقديم ادارة")
async def taqdim(i:discord.Interaction): await i.response.send_modal(ApplyModal())

@bot.event
async def on_ready():
    await bot.tree.sync(); print(f"اشتغل: {bot.user}")

bot.run(TOKEN)
