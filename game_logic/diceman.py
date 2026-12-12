from discord.ext import commands
import random
import re


class Diceman(commands.Cog):
    _PADRAO_BLOCOS = re.compile(r"[+-]?\s*[^+-]+")

    def __init__(self, bot):
        self.bot = bot

    async def breaking_it_down(self, message: str):
        message = message.strip()
        if not message:
            return []

        partes = self._PADRAO_BLOCOS.findall(message)
        return [parte.strip() for parte in partes if parte.strip()]

    async def roll_dice(self, message: str):
        dados = await self.roll_dice_details(message)
        if not dados["blocos"]:
            return "Nenhum dado para rolar."

        partes_texto = []
        for index, bloco in enumerate(dados["blocos"]):
            if bloco["kind"] == "dice":
                resultados = ", ".join(map(str, bloco["resultados"]))
                tipo = bloco["tipo"]
                texto = f"[{resultados}] {bloco['quantidade']}{tipo}{bloco['lados']}"
            else:
                valor_exibido = bloco["valor"] if index == 0 else abs(bloco["valor"])
                texto = str(valor_exibido)

            if index == 0:
                partes_texto.append(texto)
            else:
                sinal = "+" if bloco["valor"] >= 0 else "-"
                partes_texto.append(f"{sinal} {texto}")

        return f"{' '.join(partes_texto)} = {dados['total']}"

    async def roll_dice_details(self, message: str):
        grupos = await self.breaking_it_down(message)
        if not grupos:
            return {"blocos": [], "total": 0}

        blocos = []
        total = 0

        for grupo in grupos:
            parsed = await self.parse_dice(grupo)
            if not parsed:
                continue

            if parsed["kind"] == "dice":
                quantidade = parsed["quantidade"]
                lados = parsed["lados"]
                tipo = parsed["tipo"]

                resultados = []

                for _ in range(quantidade):
                    rolagem = random.randint(1, lados)
                    acumulado = rolagem

                    if tipo == "s":
                        while rolagem == lados:
                            rolagem = random.randint(1, lados)
                            acumulado += rolagem

                    resultados.append(acumulado)

                valor = sum(resultados) * parsed["sinal"]

                blocos.append({
                    "kind": "dice",
                    "tipo": tipo,
                    "resultados": resultados,
                    "quantidade": quantidade,
                    "lados": lados,
                    "valor": valor,
                })
            else:
                valor = parsed["valor"] * parsed["sinal"]
                blocos.append({
                    "kind": "modifier",
                    "valor": valor,
                })

            total += valor

        return {"blocos": blocos, "total": total}

    async def parse_dice(self, token: str):
        """Divide uma string de dados em elementos para poder rolar os dados."""
        token = token.strip()
        if not token:
            return None

        sinal = 1
        if token.startswith(("-", "+")):
            sinal = -1 if token[0] == "-" else 1
            token = token[1:].strip()
            if not token:
                return None

        if "d" not in token and "s" not in token:
            return {
                "kind": "modifier",
                "sinal": sinal,
                "valor": int(token),
            }

        tipo = "s" if "s" in token else "d"

        quantidade_str, lados_str = token.split(tipo, 1)

        quantidade = int(quantidade_str) if quantidade_str else 1
        lados = int(lados_str)

        if tipo == "s" and lados <= 1:
            raise ValueError("Dados selvagens precisam ter pelo menos 2 faces.")

        return {
            "kind": "dice",
            "tipo": tipo,
            "sinal": sinal,
            "quantidade": quantidade,
            "lados": lados,
        }

