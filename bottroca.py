import datetime
import shutil
import os
from dotenv import load_dotenv
from threading import Lock
import traceback
from telegram.ext import Updater, MessageHandler, Filters, CallbackContext, CommandHandler, CallbackQueryHandler
from telegram import Update, ParseMode, InlineKeyboardButton, InlineKeyboardMarkup
from pyzbar.pyzbar import decode
import time
from time import sleep
import cv2
import openpyxl
from modconV2 import historicoRetirada, inseretroca, consulta

print(('-=-'*5) + 'Bot Trocas' + ('-=-'*5))

barcode_data = [0]
a_lastpath = ''

load_dotenv()
TOKEN = os.getenv("TOKEN_TROCA")

senha = os.getenv("SENHA", "")
lock = Lock()
arqblock = os.path.join(os.getcwd(), 'block.txt')
trocatemp = os.path.join(os.getcwd(), 'trocatemp.txt')

def bloquearuso():
    if os.path.exists(arqblock):
        while os.path.exists(arqblock):
            sleep(1)
    else:
        open(arqblock, "w", encoding="utf-8").close()
        print("Arquivo de bloqueio criado. Continuando...")

def file_wait_read(path, seconds_to_wait = 5):
    """Espera o arquivo existir e depois o deleta"""
    a = 1
    while not os.path.exists(path):
        time.sleep(1)
        a += 1
        if a > seconds_to_wait:
            return 'noprod'
    with open(path, 'r', encoding="utf-8") as arquivo:
        content = arquivo.read()
    os.remove(path)
    return content

def button_callback(update, context):
    query = update.callback_query

    if query.data == 'retirar':
        context.user_data.clear()
        context.user_data["apenasretirar"] = True
        keyboard = [[InlineKeyboardButton("Boqueirão", callback_data="lisboq"),
                    InlineKeyboardButton("Ocian", callback_data="lisocian"),
                    InlineKeyboardButton("Estoque", callback_data="lisest")]]
        reply_markup = InlineKeyboardMarkup(keyboard)
        context.bot.send_message(chat_id=update.effective_chat.id, text="Selecione o base de onde vai retirar", reply_markup=reply_markup)

    if query.data == 'completo':
        context.user_data.clear()
        context.user_data["completo"] = True
        keyboard = [[InlineKeyboardButton("Boqueirão", callback_data="lisboq"),
                InlineKeyboardButton("Ocian", callback_data="lisocian"),
                InlineKeyboardButton("Estoque", callback_data="lisest")]
                ]
        reply_markup = InlineKeyboardMarkup(keyboard)
        context.bot.send_message(chat_id=update.effective_chat.id, text="Selecione o base de onde vai retirar", reply_markup=reply_markup)

    if query.data == 'lisboq':
        context.user_data["listando"] = True
        context.user_data["listandoboq"] = True
        context.bot.send_message(chat_id=update.effective_chat.id, text='Tudo pronto! Mande os codigos que eu vou salvar no bloco de notas de saida boqueirao!')

    if query.data == 'lisocian':
        context.user_data["listando"] = True
        context.user_data["listandooci"] = True
        context.bot.send_message(chat_id=update.effective_chat.id, text='Tudo pronto! Mande os codigos que eu vou salvar no bloco de notas de saida ocian!')

    if query.data == 'lisest':
        context.user_data["listando"] = True
        context.user_data["listandoest"] = True
        context.bot.send_message(chat_id=update.effective_chat.id, text='Tudo pronto! Mande os codigos que eu vou no bloco de notas de saida estoque!')

    if query.data == "separar":
        context.user_data.clear()
        context.user_data["listando"] = True
        context.bot.send_message(chat_id=update.effective_chat.id, text='Tudo pronto! Mande os codigos que eu vou salvar na planilha!')


def process_image(update, context):
    username = update.message.from_user.first_name
    now = datetime.datetime.now().strftime("%d-%m-%Y")

    def criabloco(nomebloco, codigo, nomeprod, numero):
        newdir = 'listas/'+ now + '/'
        os.makedirs(newdir, exist_ok=True)
        nome_arquivo = nomebloco + now + " - " + username + ".txt"
        try:
            with open(newdir + nome_arquivo, "a", encoding="utf-8") as arquivo:
                arquivo.write(codigo + ";" + str(numero) + "\n")
                context.bot.send_message(chat_id=update.effective_chat.id, text=f"*{nomeprod} {codigo} QTD: {numero}* \nSalvo no arquivo {nome_arquivo}", parse_mode=ParseMode.MARKDOWN)
        except Exception as e:
            print(e)
            context.bot.send_message(chat_id=update.effective_chat.id, text="Não foi possivel salvar no arquivo, tente novamente.", parse_mode=ParseMode.MARKDOWN)

    # Verifique se o usuário já está autenticado
    if os.path.exists('autenticados.txt'):
        with open('autenticados.txt', 'r', encoding="utf-8") as file:
            autenticados = file.read()
    else:
        with open('autenticados.txt', 'w', encoding="utf-8") as file:
            autenticados = ""

    if username in autenticados:

        if "listando" not in context.user_data:
            keyboard = [[InlineKeyboardButton("Retirar", callback_data="retirar"),
                        InlineKeyboardButton("Separar", callback_data="separar")],
                        [InlineKeyboardButton("Retirar e Separar", callback_data="completo")]
                        ]
            reply_markup = InlineKeyboardMarkup(keyboard)
            context.bot.send_message(chat_id=update.effective_chat.id, text="Vai só retirar, só separar ou os dois?", reply_markup=reply_markup)
            return

        bloquearuso()
        try:
            with lock:
                # Se o usuário está autenticado, execute a função
                # Baixa a imagem enviada pelo usuário
                photo_file = update.message.photo[-1].get_file()
                photo_file.download('image.jpg')
                img = cv2.imread('image.jpg', 0)
                img = cv2.adaptiveThreshold(img, 255, cv2.ADAPTIVE_THRESH_MEAN_C, cv2.THRESH_BINARY, 15, 10)

                # Decodifica o código de barras na imagem usando a biblioteca pyzbar
                decoded_objects = decode(img)

                # Extrai o código de barras
                if decoded_objects:
                    context.user_data[barcode_data[0]] = decoded_objects[0].data.decode()
                    context.bot.send_message(chat_id=update.effective_chat.id, text="Processando...")
                else:
                    context.bot.send_message(chat_id=update.effective_chat.id, text="Não foi possível ler o código de barras.")
                    return
                try:
                    estoque = consulta(context.user_data[barcode_data[0]])
                except Exception:
                    context.bot.send_message(chat_id=update.effective_chat.id, text="Código inválido!")
                try:
                    if "listandoboq" in context.user_data:
                        nomebloco = "SAIDA BOQUEIRAO TROCAS "
                        criabloco(nomebloco, estoque[9], estoque[0], 1)
                        unidade = "Boq"
                    if "listandooci" in context.user_data:
                        nomebloco = "SAIDA OCIAN TROCAS "
                        criabloco(nomebloco, estoque[9], estoque[0], 1)
                        unidade = "Ocian"
                    if "listandoest" in context.user_data:
                        nomebloco = "SAIDA ESTOQUE TROCAS "
                        criabloco(nomebloco, estoque[9], estoque[0], 1)
                        unidade = "Estoque"

                    if "apenasretirar" not in context.user_data:
                        mensagem = inseretroca(estoque[9])
                        mensagem[0] += f"\n*SACOLA: {mensagem[-1]}* 📝"
                        context.bot.send_message(chat_id=update.effective_chat.id, text=mensagem[0], parse_mode=ParseMode.MARKDOWN)
                    
                    if "apenasretirar" in context.user_data or "completo" in context.user_data:
                        historicoRetirada(estoque[9], 1, unidade)                  

                except Exception:
                    traceback.print_exc()
                    
        finally:
            os.remove('image.jpg')
            os.remove(arqblock)
    else:
        # Se o usuário não está autenticado, solicite a senha
        update.message.reply_text("Digite a senha para acessar esta função:")

def texto(update: Update, context: CallbackContext) -> None:
    username = update.message.from_user.first_name
    print(context.user_data)

    now = datetime.datetime.now().strftime("%d-%m-%Y")
    if "listacodigos" not in context.user_data:
        context.user_data["listacodigos"] = ""


    def criabloco(nomebloco, codigo, nomeprod, numero):
        newdir = 'listas/'+ now + '/'
        os.makedirs(newdir, exist_ok=True)
        nome_arquivo = nomebloco + now + " - " + username + ".txt"
        try:
            with open(newdir + nome_arquivo, "a", encoding="utf-8") as arquivo:
                arquivo.write(codigo + ";" + str(numero) + "\n")
                context.bot.send_message(chat_id=update.effective_chat.id, text=f"*{nomeprod} {codigo} QTD: {numero}* \nSalvo no arquivo {nome_arquivo}", parse_mode=ParseMode.MARKDOWN)
        except Exception as e:
            print(e)
            traceback.print_exc()
            context.bot.send_message(chat_id=update.effective_chat.id, text="Não foi possivel salvar no arquivo, tente novamente.", parse_mode=ParseMode.MARKDOWN)

    boasvindas = f"""Olá {update.message.from_user.first_name}, mande o codigo de barra que eu salverei na planilha de trocas!"""

    if os.path.exists('autenticados.txt'):
        with open('autenticados.txt', 'r', encoding="UTF-8") as file:
            autenticados = file.read()
    else:
        with open('autenticados.txt', 'w', encoding="UTF-8") as file:
            autenticados = ""

    if update.message.text.lower() == senha:
        with open('autenticados.txt', 'r+', encoding="UTF-8") as file:
            if username not in file.read():
                file.seek(0, 2)
                file.write('\n'+username)
        context.bot.send_message(chat_id=update.effective_chat.id, text="Senha correta!")
        context.bot.send_message(chat_id=update.effective_chat.id, text=boasvindas)
        with open('autenticados.txt', 'r', encoding="UTF-8") as file:
            autenticados = file.read()

    elif username not in autenticados:
        context.bot.send_message(chat_id=update.effective_chat.id, text="Digite a senha para usar este bot")
        return

    if username in autenticados:

        if "listando" not in context.user_data:
            keyboard = [[InlineKeyboardButton("Retirar", callback_data="retirar"),
                        InlineKeyboardButton("Separar", callback_data="separar")],
                        [InlineKeyboardButton("Retirar e Separar", callback_data="completo")]
                        ]
            reply_markup = InlineKeyboardMarkup(keyboard)
            context.bot.send_message(chat_id=update.effective_chat.id, text="Vai só retirar, só separar ou os dois?", reply_markup=reply_markup)
            return
        
        else:
            if len(update.message.text) >= 7:
                textosep = update.message.text.split(" ")
                if len(textosep) == 1:
                    textosep.append("1")
                context.bot.send_message(chat_id=update.effective_chat.id, text="Processando...")
                try:
                    estoque = consulta(textosep[0])
                    print(estoque)
                except Exception:
                    context.bot.send_message(chat_id=update.effective_chat.id, text="Código inválido!")
                try:
                    if "listandoboq" in context.user_data:
                        nomebloco = "SAIDA BOQUEIRAO TROCAS "
                        criabloco(nomebloco, estoque[9], estoque[0], textosep[1])
                        unidade = "Boq"
                    if "listandooci" in context.user_data:
                        nomebloco = "SAIDA OCIAN TROCAS "
                        criabloco(nomebloco, estoque[9], estoque[0], textosep[1])
                        unidade = "Ocian"
                    if "listandoest" in context.user_data:
                        nomebloco = "SAIDA ESTOQUE TROCAS "
                        criabloco(nomebloco, estoque[9], estoque[0], textosep[1])
                        unidade = "Estoque"

                    if "apenasretirar" not in context.user_data:
                        mensagem = inseretroca(estoque[9], trocaqtd=textosep[1])
                        context.user_data[barcode_data[0]] = textosep[0]
                        mensagem[0] += f"\n*SACOLA: {mensagem[-1]}* 📝"
                        context.bot.send_message(chat_id=update.effective_chat.id, text=mensagem[0], parse_mode=ParseMode.MARKDOWN)
                    
                    if "apenasretirar" in context.user_data or "completo" in context.user_data:
                        historicoRetirada(estoque[9], 1, unidade)
                        
                except Exception:
                    traceback.print_exc()

    else:
        context.bot.send_message(chat_id=update.effective_chat.id, text="Digite a senha para usar esse bot")
        return
        
def delultimalinha(update, context):
    #Verifica se o produto já existe na planilha
    workbook = openpyxl.load_workbook('Trocas.xlsx')
    sheet = workbook['Trocas']
    item_existe = False
    ultimalinha = sheet.max_row
    for row in sheet.iter_rows():
        if item_existe is True:
            break
        for cell in row:
            if cell.column == 3 and cell.value == context.user_data['ultprod']:
                encontrado = cell.row
                item_existe = True
                break
    if item_existe is False:
        context.bot.send_message(chat_id=update.effective_chat.id, text="Esse item não existe na planilha!")
    elif item_existe is True and context.user_data['ultope'] == 'SP': 
        if encontrado != ultimalinha:
            context.bot.send_message(chat_id=update.effective_chat.id, text='Item desfeito![2]')
            context.user_data['ultope'] = ''
        else:
            sheet.delete_rows(encontrado)
            context.bot.send_message(chat_id=update.effective_chat.id, text='Item desfeito!')
            workbook.save('Trocas.xlsx')
            context.user_data['ultope'] = ''
    elif item_existe is True and context.user_data['ultope'] == 'SQ':
        sheet.cell(row=encontrado, column=5).value -= context.user_data['qtdope']
        workbook.save('Trocas.xlsx')
        context.bot.send_message(chat_id=update.effective_chat.id, text='Quantidade retirada!')
        context.user_data['ultope'] = ''
    else:
        context.bot.send_message(chat_id=update.effective_chat.id, text='Não há operações para desfazer ou item já apagado.')

def concluir(update, context):
    if "listando" in context.user_data:
        context.user_data.pop('listando')
    if "listandooci" in context.user_data:
        context.user_data.pop('listandooci')
    if "listandoest" in context.user_data:
        context.user_data.pop('listandoest')
    if "listandoboq" in context.user_data:
        context.user_data.pop('listandoboq')

    if "apenasretirar" in context.user_data:
        context.user_data.pop('apenasretirar')
        context.bot.send_message(chat_id=update.effective_chat.id, text='Tarefa de lista concluida!')

    else:
        context.bot.send_message(chat_id=update.effective_chat.id, text='Tarefa de lista concluida!')

        keyboard = [[InlineKeyboardButton("Imprimir etiquetas", callback_data="imprimir")]]
        reply_markup = InlineKeyboardMarkup(keyboard)

    keyboard = [[InlineKeyboardButton("Retirar", callback_data="retirar"),
                InlineKeyboardButton("Separar", callback_data="separar")],
                [InlineKeyboardButton("Retirar e Separar", callback_data="completo")]
                ]
    reply_markup = InlineKeyboardMarkup(keyboard)
    context.bot.send_message(chat_id=update.effective_chat.id, text="Vai só retirar, só separar ou os dois?", reply_markup=reply_markup)


def main():
    updater = Updater(TOKEN, use_context=True)
    dp = updater.dispatcher
    dp.add_handler(CommandHandler('apagar', delultimalinha)) # type: ignore
    dp.add_handler(CommandHandler('concluir', concluir))
    dp.add_handler(MessageHandler(Filters.photo, process_image))
    dp.add_handler(MessageHandler(Filters.text, texto))
    dp.add_handler(CallbackQueryHandler(button_callback))
    updater.start_polling()
    updater.idle()

if __name__ == '__main__':
    main()
