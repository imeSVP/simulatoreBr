#!/usr/bin/env python3
# -*- coding: utf-8 -*-
import asyncio
from logging import exception
from camoufox.async_api import AsyncCamoufox
from sqlalchemy import except_
import globals_and_constants
import time
from addLogtoFile import createNewFile, addLogFile
import json
import urllib.parse
import random
import requests
from bs4 import BeautifulSoup as bs

# from lxml import etree
from tqdm import tqdm
import re
from datetime import datetime
import traceback
from TimeOutZhang import timeout, task_retry
import glob
import os
import shutil

from csvToolZ import get_csv

import tabula
import pandas as pd

import os
import sys
import numpy as np


class GetListScraper:

    USERNAME = globals_and_constants.USERNAME
    PASSWORD = globals_and_constants.PASSWORD

    datadomecodez: str
    listUrl = "-1"

    listContent = None
    br = None
    page = None
    inputDicOri = None
    personDataOri = None
    detalailsLink = []

    isFirstGetList = True
    detailsHrefs = []
    outputList = []
    outputDic ={}
    detailsHrefs.clear()
    outputDic.clear()
    outputList.clear()
    detalailsLink.clear()
    
    minPayNr = 50
    maxPayNr = 50
    nowPayNr = 50

    csvFileName = None
    @task_retry(max_retry_count=2)
    def __init__(self, port, inputDicOri, nowPayNr):
        errString = ""
        self.datadomeCodez = "null"
        self.inputDicOri = inputDicOri
        self.nowPayNr = nowPayNr
        if sys.platform == 'win32':
            asyncio.set_event_loop_policy(asyncio.WindowsProactorEventLoopPolicy())
        try:
            asyncio.run(self.run(port))
        except:
            errString = f"fillFormError: {traceback.format_exc()}"
            raise BaseException(errString)


    def __del__(self):

        addLogFile("info_del", "__del__")
    
    async def set_range_value(self, page, target_value):
        """设置 range 滑块值"""
        try:
            await page.locator("input[type='range']").wait_for(state="visible", timeout=30000)
            await asyncio.sleep(0.5)

            decreaseBtn = page.locator('(//button[contains(@class,"hover:text-(--green-default)")])[2]')
            increaseBtn = page.locator('(//button[contains(@class,"hover:text-(--green-default)")])[3]')

            numeroRateCheck = page.locator('//span[text()="numero rate"]/following-sibling::div')

            for i in range(8):
                nowRate = int((await numeroRateCheck.inner_text()).strip())

                if nowRate < target_value:
                    await increaseBtn.click()
                elif nowRate > target_value:
                    await decreaseBtn.click()
                else:
                    break

                await asyncio.sleep(1)

            return True

        except Exception as e:
            print(f"失败: {e}")
            import traceback
            traceback.print_exc()
            return False


    async def read_pdf_tables(self, pdf_path):
        """用tabula读取PDF中的所有表格"""
        
        try:
            tables = tabula.read_pdf(
                pdf_path,
                pages='all',
                multiple_tables=True,
                lattice=True,
                pandas_options={'header': None}
            )
            
            # 如果没找到，试试stream模式
            if not tables:
                tables = tabula.read_pdf(
                    pdf_path,
                    pages='all',
                    multiple_tables=True,
                    lattice=False,
                    stream=True,
                    pandas_options={'header': None}
                )
            
            # 清理空表格
            clean_tables = []
            for df in tables:
                if not df.empty:
                    df = df.dropna(how='all')
                    df = df.reset_index(drop=True)
                    clean_tables.append(df)
            
            return clean_tables
            
        except Exception as e:
            print(f"❌ 读取PDF失败: {e}")
            return []      
    
    async def df_to_dict(self, df):
        """将两列的DataFrame转为字典"""
        def clean_text(text):
            """清理所有特殊字符"""
            if not isinstance(text, str):
                return text
            
            # 1. 替换换行符
            text = text.replace('\r\n', ' ')
            text = text.replace('\r', ' ')
            text = text.replace('\n', ' ')
            
            # 2. 替换Unicode项目符号
            text = text.replace('\uf0b7', '•')
            
            # 3. 替换不换行空格
            text = text.replace('\xa0', ' ')
            
            # 4. 替换零宽空格
            text = text.replace('\u200b', '')
            text = text.replace('\u200c', '')
            text = text.replace('\u200d', '')
            
            # 5. 替换多个空格为一个
            text = ' '.join(text.split())
            
            # 6. 清理开头和结尾空格
            text = text.strip()
            
            return text
        
        result = {}
        
        for _, row in df.iterrows():
            key = clean_text(str(row[0]).strip() if pd.notna(row[0]) else '')
            try:
                value = str(row[1]).strip() if pd.notna(row[1]) else ''
            except:
                value = None
            if key:
                result[key] = clean_text(value)
        
        return result


    @task_retry(max_retry_count=5)
    async def fillForm(self):
        csvFolderPath = globals_and_constants.csvFolderPath
        nowtime = datetime.now().strftime("%Y%m%d%H%M%S")
        csvFileName = f"{csvFolderPath}/outputSantader{nowtime}.csv"

        addLogFile("inputDicOri_fillForm", self.inputDicOri)

        page = self.page
        if page is None:
            raise Exception("page is None")

        await asyncio.sleep(2)

        try:
            await page.wait_for_load_state("networkidle", timeout=60000)
        except:
            pass

        motoriBtn = page.locator('//input[@value="AUN"]/..')
        await motoriBtn.click()

        await asyncio.sleep(0.5)
        proseguiBtn = page.locator('//button[text()="Prosegui"]')
        await proseguiBtn.click()

        await asyncio.sleep(1)
        motoriBtn = page.locator('//input[@value="AUP"]/..')
        await motoriBtn.click()

        await asyncio.sleep(0.5)
        proseguiBtn = page.locator('//button[text()="Prosegui"]')
        await proseguiBtn.click()

        await asyncio.sleep(1)

        motoriBtn = page.locator('//span[text()="Altro Importo"]/..')
        await motoriBtn.click()

        await asyncio.sleep(0.5)

        inputAmountNr = self.inputDicOri['total_amount']
        inputAmountSel = page.locator('//input[@placeholder="Inserisci un importo tra 1.500 € e 30.000 €"]')
        await inputAmountSel.fill(str(inputAmountNr))

        await asyncio.sleep(0.5)
        proseguiBtn = page.locator('//button[text()="Prosegui"]')
        await proseguiBtn.click()

        await asyncio.sleep(2)

        async def download_and_parse(insurance, pdffilePath, target_path):
            os.makedirs(pdffilePath, exist_ok=True)
            os.makedirs(target_path, exist_ok=True)

            pdfBtn = page.locator('//label[contains(text(),"Modulo SECCI")]').last

            input_id = self.inputDicOri['id']
            nowTimez = datetime.now().strftime("%Y%m%d%H%M%S")

            pdfName = f"BCC_INPUT_{insurance}_{input_id}{nowTimez}.pdf"
            new_path = os.path.join(pdffilePath, pdfName)
            target_file = os.path.join(target_path, pdfName)

            # 点击下载按钮，直接捕获浏览器下载事件
            async with page.expect_download(timeout=60000) as download_info:
                await pdfBtn.click()

            download = await download_info.value
            await download.save_as(new_path)

            if not os.path.exists(new_path) or os.path.getsize(new_path) == 0:
                raise Exception(f"PDF下载失败: {new_path}")

            # 检查文件是否为有效PDF
            with open(new_path, 'rb') as f:
                pdf_header = f.read(5)

            if pdf_header != b'%PDF-':
                raise Exception(f"下载内容不是有效PDF: {new_path}")

            pdfTables = await self.read_pdf_tables(new_path)

            pdfDic = {}
            for n, pdftableItem in enumerate(pdfTables):
                pdfDic[n] = await self.df_to_dict(pdftableItem)

            addLogFile('pdf', pdfDic)

            await self.getDetails(pdfDic, insurance == "YES", csvFileName)

            if os.path.exists(target_file):
                os.remove(target_file)

            shutil.move(new_path, target_path)

        rateList = [12, 24, 36, 42, 48, 60, 72, 84]

        for rateItem in tqdm(rateList, desc="rate:", leave=False):

            rangeinput = page.locator('//input[@type="range"]')
            await rangeinput.wait_for(state="visible", timeout=10000)

            try:
                await page.wait_for_load_state("networkidle", timeout=60000)
            except:
                pass

            await self.set_range_value(page, rateItem)

            numeroRateCheck = page.locator('//span[text()="numero rate"]/following-sibling::div')
            nowRate = int((await numeroRateCheck.inner_text()).strip())

            addLogFile('nowRate', nowRate)

            await asyncio.sleep(1)

            proseguiBtn = page.locator('//button[text()="Prosegui"]')
            await proseguiBtn.click()

            await asyncio.sleep(2)

            rataConAssiBtn = page.locator('//span[contains(text(),"Rata con assicurazione:")]')
            await rataConAssiBtn.click()

            await asyncio.sleep(2)

            # YES：有保险
            await download_and_parse(
                "YES",
                "./downloads/BCC/YES",
                "./pdf/BCC/YES"
            )

            await asyncio.sleep(1)

            rataConAssiBtn = page.locator('//span[contains(text(),"Rata senza assicurazione:")]')
            await rataConAssiBtn.click()

            await asyncio.sleep(2)

            # NO：无保险
            await download_and_parse(
                "NO",
                "./downloads/BCC/NO",
                "./pdf/BCC/No"
            )

            await asyncio.sleep(1)

            backBtn = page.locator('(//button[contains(@class,"hover:text-(--green-default)")])[1]')
            await backBtn.click()

        self.csvFileName = csvFileName
        return


    async def getDetails(self, pdfDic, isAssicurazione, csvFileName):

        willContinue = False
        errStr = ""
        page = self.page
        if page is None:
            raise Exception("page is None")

        outputDic = {}
        errStr = ""

        TS00 = self.inputDicOri['ENTITY']
        TS01 = None
        TS02 = None
        TS03 = None
        TS04 = None
        TS05 = None
        TS06 = None
        TS07 = None
        TS08 = None
        TS09 = None
       
        TS10 = None
        TS11 = None
        TS12 = None
        TS13 = None
        TS14 = None
        TS15 = None
        TS16 = None
        TS17 = None
        TS18 = None
        TS19 = None
        
        TS20 = None 
        TS21 = None
        TS22 = None
        TS23 = None
        TS24 = None
        TS25 = None
        TS26 = None
        TS27 = None
        TS28 = None
        TS29 = None
        
        TS30 = None 
        TS31 = None
        TS32 = None
        TS33 = None
        TS34 = None
        TS35 = None
        TS36 = None
        TS37 = None
        ''' 
        TS01 = contentPText.split('prestito personale del valore di €')[1].split(",00")[0].replace('.','').strip()
        TS17 = contentPText.split(',00 da restituire in')[1].split("rate mensili ognuna")[0].replace('.','').strip()
        TS35 = contentPText.split('importo totale dovuto dal consumatore €')[1].split(". TAN")[0].replace('.','').strip()
        TS07 = contentPText.split('. TAN')[1].split("%")[0].replace('.','').strip()
        TS09 = contentPText.split('- TAEG')[1].split("%")[0].replace('.','').strip()
        TS20 = contentPText.split(', istruttoria €')[1].split(", incasso rata")[0].replace('.','').strip()
        TS26 = contentPText.split(', incasso rata €')[1].split("cad.")[0].replace('.','').strip()

        TS13 = contentPText.split('rate mensili ognuna di €')[1].split(", importo totale dovuto ")[0].replace('.','').strip()
        '''


        TS01Str = pdfDic[2]["Importo totale del credito Limite massimo o somma totale degli importi messi a disposizione del consumatore."]
        TS17Str = pdfDic[2]["Rate ed, eventualmente, loro ordine di imputazione"]
        TS3536Str = pdfDic[2]["Importo totale dovuto dal consumatore Importo del capitale preso in prestito, più gli interessi e i costi connessi al credito."]
        
        TS0708Str = pdfDic[3]["Tasso di interesse o (se applicabili) tassi di interesse diversi che si applicano al Contratto di credito (TAN)"]
        TS0910Str = pdfDic[3]["Tasso annuo effettivo globale (TAEG) Costo totale del credito espresso in percentuale, calcolata su base annua, dell’importo totale del credito. Il TAEG consente al consumatore di confrontare le varie offerte."]
        TS232021Str = pdfDic[4]["Eventuali altri costi derivanti dal Contratto di credito"]


        TS01 = TS01Str.split('di cui')[0].replace('€','').strip()
        TS17 = TS17Str.split('Numero rate:')[1].split('Periodicità Mensile')[0]\
                .replace('€','').strip()
        TS0708 = TS0708Str.split('TAN')[1].split('fisso dalla')[0]\
                .replace('%','').strip()
        TS0910 = TS0910Str.split('TAEG')[1].split('%')[0].strip()
        TS2321 = TS232021Str.split('Spesa mensile gestione pratica')[1]\
                .split('€')[0].strip()
        TS20 = TS232021Str.split('Spese istruttoria/Commissioni')[1]\
                .split('€')[0].strip()



        if isAssicurazione:
            TS37 = TS01Str.split('€ di cui')[1]\
                .split('Assicurazione')[0].replace('€','').strip()
            TS14 = TS17Str.split('Importo rata:')[1].split('Numero rate:')[0]\
                .replace('€','').strip()
            TS36 = TS3536Str.replace('€','').strip()
            TS08 = TS0708
            TS10 = TS0910
            TS23 = TS2321
            TSrataMensile = TS14
        

        else:
            TS13 = TS17Str.split('Importo rata:')[1].split('Numero rate:')[0]\
                .replace('€','').strip()
            TS35 = TS3536Str.replace('€','').strip()
            TS07 = TS0708
            TS09 = TS0910
            TS21 = TS2321
            TSrataMensile = TS13


        outputDic["fetching_date"] = datetime.now().strftime("%Y-%m-%d")
        outputDic["id_input"] = self.inputDicOri['id']
        outputDic["rata_mensile"] = TSrataMensile
        
        outputDic["TS00"] = TS00
        outputDic["TS01"] = TS01
        outputDic["TS02"] = TS02
        outputDic["TS03"] = TS03
        outputDic["TS04"] = TS04
        outputDic["TS05"] = TS05
        outputDic["TS06"] = TS06
        outputDic["TS07"] = TS07
        outputDic["TS08"] = TS08
        outputDic["TS09"] = TS09

        outputDic["TS10"] = TS10
        outputDic["TS11"] = TS11
        outputDic["TS12"] = TS12
        outputDic["TS13"] = TS13
        outputDic["TS14"] = TS14
        outputDic["TS15"] = TS15
        outputDic["TS16"] = TS16
        outputDic["TS17"] = TS17
        outputDic["TS18"] = TS18
        outputDic["TS19"] = TS19

        outputDic["TS20"] = TS20
        outputDic["TS21"] = TS21
        outputDic["TS22"] = TS22
        outputDic["TS23"] = TS23
        outputDic["TS24"] = TS24
        outputDic["TS25"] = TS25
        outputDic["TS26"] = TS26
        outputDic["TS27"] = TS27
        outputDic["TS28"] = TS28
        outputDic["TS29"] = TS29

        outputDic["TS30"] = TS30
        outputDic["TS31"] = TS31
        outputDic["TS32"] = TS32
        outputDic["TS33"] = TS33
        outputDic["TS34"] = TS34
        outputDic["TS35"] = TS35
        outputDic["TS36"] = TS36
        outputDic["TS37"] = TS37

        addLogFile('outputDic', outputDic)
        self.outputDic = outputDic
        get_csv(outputDic,csvFileName) 
        
        







    async def brInit(self, port):


            
        target_url = "https://www.crediper.it/preventivatore/simulatore"
        # 【时空统一伪装】：在上下文中直接下发意大利环境与罗马时区，使浏览器指纹与你的意大利住宅 IP 完美重合
        context = await self.br.new_context(
            locale="it-IT",
            timezone_id="Europe/Rome"  # 强制锁定罗马时区，斩断时区差引发的 Bot 标记
        )
        page = await context.new_page()
        addLogFile("info",f"====== 2. 正在通过域名代理跨越 DataDome 边界: {target_url} ======")
        
        await page.goto('https://api.ipify.org?format=json')

        await asyncio.sleep(4)
        # 发起请求。由于经过海外住宅网络域名路由，我们将超时时间放宽至 35 秒以应对国际链路抖动
        await page.goto(target_url, wait_until="domcontentloaded", timeout=35000)
        
        # 成功进站后，给予探针 JavaScript 4 秒的数据比对与信任刷新时间
        await asyncio.sleep(4)
        
        title = await page.title()
        current_url = page.url
        content = await page.content()

        self.context = context
        self.page = page

        await asyncio.sleep(4)


    async def run(self, port):
        proxy_config = {
            "server": f"http://{globals_and_constants.ENDPOINT}:{port}",
            "username": globals_and_constants.USERNAME,
            "password": globals_and_constants.PASSWORD
        }
        addLogFile("info", "====== 1. [完美域名合体] 正在初始化 Camoufox 内核并绑定住宅代理 ======")

        async with AsyncCamoufox(
            headless=False,             # Windows Server 上可直接开启高效后台无头模式
            proxy=proxy_config,         # 绑定您提供的有密住宅代理
            os="windows",               # 模拟的用户操作系统指纹，与您的宿主机完美共鸣
            geoip=True,                 # 根据代理 IP 自动下发同步意大利当地时区、语言环境
            humanize=True,
            block_images=False,         # 必须保持图片加载，用以通过 DataDome 隐式的画布图形校验
        ) as browser:
            self.br = browser 
            await asyncio.wait_for(self.brInit(port), timeout=100)
            await asyncio.wait_for(self.fillForm(), timeout=200)
            fillFormState = True
            await asyncio.sleep(2)



def getList(inputDicOri):
    errString = ""
    addLogFile("inputDicOri", inputDicOri)
    globals_and_constants.set_value("accept-la", "it-it")
    isStateOk = False
    outputDic = {}
    outputDic.clear()

    outputList = []
    outputList.clear()
    nowPayNr = 50
    maxPayNr = 50
    csvFileName = None 
    for j in range(70):
        
        for k in range(1):

            port = globals_and_constants.INIT_PORTS[0]
            globals_and_constants.set_value("port", port)
            try:
                scraper = GetListScraper(port, inputDicOri, nowPayNr)
                # listContent = scraper.listContent
                outputDic = scraper.outputDic.copy()
                scraper.detailsHrefs.clear()
                scraper.outputDic.clear()
                scraper.detalailsLink.clear()
                nowPayNr = scraper.nowPayNr
                maxPayNr = scraper.maxPayNr
                csvFileName = scraper.csvFileName
                isStateOk = True
                outputList.append(outputDic)
                del scraper
                break
            except:
                errString = f"fillFormError: {traceback.format_exc()}"
                addLogFile("errGetList", errString)
                continue

        if not isStateOk:
            raise Exception(errString)

        addLogFile("nowPayNr >= maxPayNr", f"{nowPayNr} - {maxPayNr}")
        if nowPayNr >= maxPayNr:

            break
        nowPayNr = nowPayNr + 5
    if csvFileName is None:
        return False, "csv file is None", [], None
    else: 
        return True, "", outputList, csvFileName


if __name__ == "__main__":
    globals_and_constants._init()

    createNewFile()
    inputDicOri = {
        'id': 1, 
        'ENTITY': 'SANTANDER', 
        'total_amount': 18500, 
        'ON_OFF': 1
    }
    getList(inputDicOri)

