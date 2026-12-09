import random
import re


class Diceman():
    def __init__(self, bot):
        self.bot = bot

    async def breaking_it_down(self, message: str):
        message = message.strip()
        if not message:
            return []

        partes = re.findall(r"[+-]?\s*[^+-]+", message)
        return [parte.strip() for parte in partes if parte.strip()]

    async def roll_dice(self, message: str):
        dados = await self.roll_dice_details(message)
        if not dados["blocos"]:
            return "Nenhum dado para rolar."

        partes_texto = []
        for index, bloco in enumerate(dados["blocos"]):
            if bloco["kind"] == "dice":
                sufixo = "!" if bloco.get("explosivo", False) else ""
                texto = f"[{', '.join(str(v) for v in bloco['resultados'])}] {bloco['quantidade']}d{bloco['lados']}{sufixo}"
            else:
                texto = str(bloco["valor"])

            if index == 0:
                partes_texto.append(texto)
            else:
                if bloco["kind"] == "modifier":
                    sinal = "+" if bloco["valor"] >= 0 else "-"
                    partes_texto.append(f"{sinal} {abs(bloco['valor'])}")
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
                resultados = []
                for _ in range(parsed["quantidade"]):
                    total_dado = 0
                    while True:
                        valor = random.randint(1, parsed["lados"])
                        total_dado += valor
                        if not parsed["explosivo"] or valor != parsed["lados"]:
                            break

                    resultados.append(total_dado)

                valor = sum(resultados) * parsed["sinal"]
                blocos.append({
                    "kind": "dice",
                    "resultados": resultados,
                    "quantidade": parsed["quantidade"],
                    "lados": parsed["lados"],
                    "explosivo": parsed["explosivo"],
                    "valor": valor,
                })
                total += valor
            else:
                valor = parsed["valor"] * parsed["sinal"]
                blocos.append({
                    "kind": "modifier",
                    "valor": valor,
                })
                total += valor

        return {"blocos": blocos, "total": total}

    async def parse_dice(self, token: str):
        """
        Divide uma string de dados em elementos para poder rolar os dados.
        """
        token = token.strip()
        if not token:
            return None

        sinal = 1
        if token.startswith("-"):
            sinal = -1
            token = token[1:]
        elif token.startswith("+"):
            token = token[1:]

        token = token.strip()
        if not token:
            return None

        explosivo = False
        if token.startswith("!"):
            explosivo = True
            token = token[1:]
        if token.endswith("!"):
            explosivo = True
            token = token[:-1]

        token = token.strip()
        if not token:
            return None

        if "d" not in token:
            return {
                "kind": "modifier",
                "sinal": sinal,
                "valor": int(token),
            }

        quantidade_str, lados_str = token.split("d", 1)
        quantidade = 1 if quantidade_str == "" else int(quantidade_str)
        lados = int(lados_str)

        return {
            "kind": "dice",
            "sinal": sinal,
            "quantidade": quantidade,
            "lados": lados,
            "explosivo": explosivo,
        }
