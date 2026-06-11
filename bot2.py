import os
import discord
from discord.ext import commands

intents = discord.Intents.default()
intents.message_content = True
bot = commands.Bot(command_prefix="!", intents=intents)

# HIER DEINE RICHTIGE ROLLEN-ID FEST EINGETRAGEN
ROLLEN_ID = 1224298627430875167 

POSITIONS = [
    discord.SelectOption(label="Torwart (TW)", value="TW", emoji="🧤"),
    discord.SelectOption(label="Innenverteidiger (IV)", value="IV", emoji="🛡️"),
    discord.SelectOption(label="Außenverteidiger (LV/RV)", value="AV", emoji="🏃"),
    discord.SelectOption(label="Defensives Mittelfeld (ZDM)", value="ZDM", emoji="🧠"),
    discord.SelectOption(label="Zentrales Mittelfeld (ZM)", value="ZM", emoji="🔄"),
    discord.SelectOption(label="Zentrales Offensives Mittelfeld (ZOM)", value="ZOM", emoji="🪄"), # ZOM HIER HINZUGEFÜGT
    discord.SelectOption(label="Flügelspieler (LF/RF)", value="Flügel", emoji="⚡"),
    discord.SelectOption(label="Stürmer (ST)", value="ST", emoji="⚽")
]

class PositionSelect(discord.ui.Select):
    def __init__(self, view_instance):
        super().__init__(placeholder="Wähle deine Position...", min_values=1, max_values=1, options=POSITIONS)
        self.view_instance = view_instance

    async def callback(self, interaction: discord.Interaction):
        spieler_name = interaction.user.display_name
        gewaehlte_pos = self.values[0]
        self.view_instance.teilnehmer[interaction.user.id] = (spieler_name, gewaehlte_pos)
        await self.view_instance.main_message.edit(embed=self.view_instance.erstelle_embed())
        await interaction.response.edit_message(content=f"✅ Du hast dich als **{gewaehlte_pos}** eingetragen!", view=None)

class TurnierAnmeldungView(discord.ui.View):
    def __init__(self, info_text):
        super().__init__(timeout=None)
        self.teilnehmer = {}
        self.info_text = info_text
        self.main_message = None

    def erstelle_embed(self):
        embed = discord.Embed(
            title="📅 Fc Katalonia Matchday", 
            description=f"ℹ️ **Termin:** {self.info_text}\n\nKlicke unten auf **Teilnehmen**, um dich einzutragen!", 
            color=discord.Color.blue()
        )
        
        if not self.teilnehmer:
            embed.add_field(name="Aufstellung:", value="*Noch keine Anmeldungen*", inline=False)
        else:
            liste_text = ""
            for i, (name, pos) in enumerate(self.teilnehmer.values(), start=1):
                liste_text += f"{i}. **{name}** ({pos})\n"
            embed.add_field(name="Aufstellung:", value=liste_text, inline=False)
            
        return embed

    @discord.ui.button(label="Teilnehmen", style=discord.ButtonStyle.green, custom_id="join_btn")
    async def teilnehmen(self, interaction: discord.Interaction, button: discord.ui.Button):
        dropdown_view = discord.ui.View()
        dropdown_view.add_item(PositionSelect(self))
        await interaction.response.send_message("Auf welcher Position spielst du?", view=dropdown_view, ephemeral=True)

    @discord.ui.button(label="Abmelden", style=discord.ButtonStyle.red, custom_id="leave_btn")
    async def abmelden(self, interaction: discord.Interaction, button: discord.ui.Button):
        if interaction.user.id in self.teilnehmer:
            del self.teilnehmer[interaction.user.id]
            await self.main_message.edit(embed=self.erstelle_embed())
            await interaction.response.send_message("Du hast dich abgemeldet.", ephemeral=True)
        else:
            await interaction.response.send_message("Du warst gar nicht angemeldet!", ephemeral=True)

@bot.event
async def on_ready():
    print(f"Bot ist online als {bot.user}")

@bot.command()
async def termin(ctx, *, info: str = "Keine Details angegeben"):
    view = TurnierAnmeldungView(info_text=info)
    await ctx.message.delete()
    
    rollen_ping = f"<@&{ROLLEN_ID}>"
    
    msg = await ctx.send(content=rollen_ping, embed=view.erstelle_embed(), view=view)
    view.main_message = msg

# ZIEHT DAS TOKEN SICHER AUS DEN RENDER-ENVIRONMENT-EINSTELLUNGEN
TOKEN = os.getenv("DISCORD_TOKEN")
bot.run(TOKEN)