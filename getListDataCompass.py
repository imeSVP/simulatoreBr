#!/usr/bin/env python3
# -*- coding: utf-8 -*-
#

from camoufox.async_api import AsyncCamoufox
import asyncio
from logging import exception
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

from csvToolZ import get_csv
import os
import sys
import numpy as np


country = "it"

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


    @task_retry(max_retry_count=2)
    def __init__(self, port, inputDicOri, nowPayNr, csvFileName):
        self.csvFileName = csvFileName
        self.nowPayNr = nowPayNr

        self.datadomeCodez = "null"
        self.inputDicOri = inputDicOri
        self.cookie_file = ".session.dat"
        if sys.platform == 'win32':
            asyncio.set_event_loop_policy(asyncio.WindowsProactorEventLoopPolicy())
        try:
            asyncio.run(self.run(port))
        except:
            errString = f"fillFormError: {traceback.format_exc()}"
            raise BaseException(errString)



    def __del__(self):

        addLogFile("info_del", "__del__")


    @task_retry(max_retry_count=2)
    async def fillForm(self):
        addLogFile("inputDicOri_fillForm", self.inputDicOri)
        '''
        {'id': 1, 'ENTITY': 'COMPASS', 'total_amount': 1000,
        'monthly_repayment': 50, 'PURPOSE': 'Spese familiari', 'ON_OFF': 1}
        '''
        page = self.page
        if page is None:
            raise Exception("page is None")

        await asyncio.sleep(2)
        try:
            acceptCookieBtn = page.locator('//button[contains(text(),"Accetta tutti i cookie")]')
            await acceptCookieBtn.click(timeout=5000)
            await asyncio.sleep(1)
        except:
            pass

        total_amount_sel = page.locator('input#loan')
        total_amount_int = int(self.inputDicOri['total_amount'])
        total_amount_persent = (total_amount_int-1000)/290

        await page.evaluate("""(value) => {
            const elem = document.querySelector('input#loan');
            elem.value = value;
            elem.dispatchEvent(new Event('input', { bubbles: true }));
            elem.dispatchEvent(new Event('change', { bubbles: true }));
        }""", str(total_amount_persent))

        minpaySel = page.locator('((//div[@class="range-caption"])[2]/span)[1]')
        minpayStr = int((await minpaySel.inner_text()).replace(".", "").replace("€", "").strip())
        addLogFile('minpayStr', minpayStr)

        maxpaySel = page.locator('((//div[@class="range-caption"])[2]/span)[2]')
        maxpayStr = int((await maxpaySel.inner_text()).replace(".", "").replace("€", "").strip())
        addLogFile('maxpayStr', maxpayStr)

        self.minPayNr = minpayStr
        self.maxPayNr = maxpayStr

        monthly_repayment_int = self.nowPayNr
        nowPaySel = page.locator('(//div[@class="range-tooltip"])[2]')
        nowPayStr = int((await nowPaySel.inner_text()).replace('€', '').replace('.', '').strip())
        addLogFile('nowPayStr', nowPayStr)

        if maxpayStr == minpayStr:
            repay_persent = 0
        else:
            step = 1
            n = int(100/step)
            for i in range(200):
                nowPersent = i*100 / n
                await page.evaluate("""(value) => {
                    const elem = document.querySelector('#installment');
                    elem.value = value;
                    elem.dispatchEvent(new Event('input', { bubbles: true }));
                    elem.dispatchEvent(new Event('change', { bubbles: true }));
                }""", str(nowPersent))

                nowPaySel = page.locator('(//div[@class="range-tooltip"])[2]')
                nowPayStr = int((await nowPaySel.inner_text()).replace('€', '').replace('.', '').strip())
                addLogFile('nowPayStr', f"{i}: {nowPayStr} -- {monthly_repayment_int}")

                if nowPayStr >= monthly_repayment_int:
                    self.nowPayNr = nowPayStr
                    break

        addLogFile("info", f"find pay {nowPayStr} -- {monthly_repayment_int}")

        purpose_sel = page.locator('button#loan-purpose')
        await purpose_sel.click()

        await asyncio.sleep(1)
        purpose_str = self.inputDicOri['PURPOSE']
        purpose_li = page.locator(f'//li/span[contains(text(),"{purpose_str}")]')

        try:
            await purpose_li.click(timeout=5000)
        except:
            closebtn = page.locator('//button[@aria-label="Close modal"]')
            await closebtn.click()
            await asyncio.sleep(1)

            purpose_sel = page.locator('button#loan-purpose')
            await purpose_sel.click()
            await asyncio.sleep(1)

            purpose_li = page.locator(f'//li/span[contains(text(),"{purpose_str}")]')
            await purpose_li.click()

        submitBtn = page.locator('//button/p[text()="CONTINUA"]')
        await submitBtn.click()

        try:
            testSel = page.locator('//p[contains(., "Importo totale credito")]')
            await testSel.wait_for(state="visible", timeout=2000)
            a = await testSel.inner_text()
        except:
            raise Exception("cannot go to deteal page")


    async def getDetails(self):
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

        TS01Sel = page.locator('//span[contains(text(),"Importo totale credito:")]/..')
        await TS01Sel.wait_for(state="visible", timeout=2000)
        TS01 = (await TS01Sel.inner_text()).split(":")[1].replace("€", "").strip()

        TS3334Sel = page.locator('//span[contains(text(),"Importo totale dovuto:")]/..')
        await TS3334Sel.wait_for(state="visible", timeout=2000)
        TS3334Text = await TS3334Sel.inner_text()
        TS33 = TS3334Text.split('da MIN')[1].split(' € a MAX')[0].strip()
        TS34 = TS3334Text.split(' € a MAX')[1].replace("€", "").strip()

        TS0304Sel = page.locator('//span[contains(text(),"TAN:")]/..').first
        await TS0304Sel.wait_for(state="visible", timeout=2000)
        TS0304Text = await TS0304Sel.inner_text()
        if 'da MIN' in TS0304Text:
            TS03 = TS0304Text.split('da MIN')[1].split('a MAX')[0].replace("%", "").strip()
            TS04 = TS0304Text.split('a MAX')[1].replace("%", "").strip()
        else:
            TS03 = TS0304Text.split('da')[1].split('a')[0].replace("%", "").strip()
            TS04 = TS0304Text.split('a')[1].replace("%", "").strip()



        TS0506Sel = page.locator('//span[contains(text(),"TAEG:")]/..').first
        await TS0506Sel.wait_for(state="visible", timeout=2000)
        TS0506Text = await TS0506Sel.inner_text()
        TS05 = TS0506Text.split('da MIN ')[1].split('a MAX')[0].replace("%", "").strip()
        TS06 = TS0506Text.split('a MAX')[1].replace("%", "").strip()

        TS1112Sel = page.locator('//span[contains(text(),"Importo rata:")]/..')
        await TS1112Sel.wait_for(state="visible", timeout=2000)
        TS1112Text = await TS1112Sel.inner_text()
        TS11 = TS1112Text.split("nell'intervallo tra")[1].split('(per durata pari a ')[0].replace("€", "").strip()
        TS12 = TS1112Text.split(' mesi) e')[1].split('(per durata pari a ')[0].replace("€", "").strip()

        TS1819Sel = page.locator('//span[contains(text(),"Spese di istruttoria finanziate:")]/..')
        await TS1819Sel.wait_for(state="visible", timeout=2000)
        TS1819Text = await TS1819Sel.inner_text()
        addLogFile("TS1819Sel", TS1819Text)

        if 'da' in TS1819Text:
            TS18 = TS1819Text.split("da")[1].split('€ a')[0].replace("€", "").strip()
            TS19 = TS1819Text.split(' a')[1].replace("€", "").strip()
        else:
            TS18 = TS1819Text.split(":")[1].replace("€", "").strip()
            TS19 = TS1819Text.split(":")[1].replace("€", "").strip()

        TS2425Sel = page.locator('//span[contains(text(),"Commissioni di incasso e gestione pratica")]/..')
        await TS2425Sel.wait_for(state="visible", timeout=2000)
        TS2425Text = await TS2425Sel.inner_text()

        if 'da' in TS2425Text:
            TS24 = TS2425Text.split("da")[1].split(' a')[0].replace("€", "").strip()
            TS25 = TS2425Text.split(' a')[1].replace("€", "").replace("rata;", "").strip()
        else:
            TS24 = TS2425Text.split(":")[1].replace("€", "").replace("rata;", "").strip()
            TS25 = TS2425Text.split(":")[1].replace("€", "").replace("rata;", "").strip()

        TS15165Sel = page.locator('//span[contains(text(),"Durata totale del finanziamento:")]/..')
        await TS15165Sel.wait_for(state="visible", timeout=2000)
        TS15165Text = await TS15165Sel.inner_text()

        if 'da' in TS15165Text:
            TS15 = TS15165Text.split("da MIN")[1].split('a MAX')[0].split('mese')[0].replace("mesi", "").strip()
            TS16 = TS15165Text.split('a MAX')[1].split('mese')[0].replace("mesi", "").strip()
        else:
            TS15 = TS15165Text.split(":")[1].replace("mese", "").replace("mesi", "").replace(";", "").strip()
            TS16 = TS15165Text.split(":")[1].replace("mese", "").replace("mesi", "").replace(";", "").strip()

        TS2728Sel = page.locator('(//span[contains(text(),"TAN: ")]/..)[1]')
        await TS2728Sel.wait_for(state="visible", timeout=2000)
        TS2728Text = await TS2728Sel.inner_text()
        TS27 = TS2728Text.split("da")[1].split("a")[0].replace("%", "").strip()
        TS28 = TS2728Text.split(" a")[1].replace("%", "").strip()

        TS2930Sel = page.locator('(//span[contains(text(),"TAEG: ")]/..)[1]')
        await TS2930Sel.wait_for(state="visible", timeout=2000)
        TS2930Text = await TS2930Sel.inner_text()
        TS29 = TS2930Text.split("MIN ")[1].split("a MAX")[0].replace("%", "").strip()
        TS30 = TS2930Text.split("a MAX")[1].replace("%", "").strip()

        outputDic["fetching_date"] = datetime.now().strftime("%Y-%m-%d")
        outputDic["id_input"] = self.inputDicOri['id']
        outputDic["rata_mensile"] = self.nowPayNr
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

        # addLogFile('outputDic', outputDic)
        self.outputDic = outputDic
        get_csv(outputDic, self.csvFileName)






    async def brInit(self, port):


        pass

        target_url = f"https://www.compass.it/simulatore-prestito-online/"
            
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
        addLogFile("info","====== 3. 正在执行 2026 DataDome 拦截状态安全复检 ======")
        if "Access Denied" in title or "dd=" in current_url or "captcha" in content.lower():
            addLogFile("info","❌ [拦截报警]：当前环境由于无历史 Cookie 支撑，在前台弹出了滑块！")
            addLogFile("info","💡 解决方案：因为目前是有头模式，请直接在弹出的 Firefox 窗口中【手动拉一次滑块】！")
            addLogFile("info","   只要手动滑过去这一次，内核拿到高分 Cookie，后文永久免滑块！")
            
            # 阻塞检测直到手动滑块完成
            while "captcha" in (await page.content()).lower():
                await asyncio.sleep(2)
            addLogFile("info","🎉 [手动辅助成功]：滑块已解开，信任 Cookie 已成功捕获！")
        else:
            addLogFile("info","🎉 [突破成功]：太不可思议了！域名住宅代理 + Camoufox 定制指纹完美融合，直接免滑块无感穿透！")
            addLogFile("info",f"👉 成功加载的页面标题(Title): {title}")
            addLogFile("info",f"👉 当前页面真实 URL: {current_url}")
        self.context = context
        self.page = page

        await asyncio.sleep(4)
        await page.wait_for_load_state("load")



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
            await self.getDetails()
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
    csvFolderPath = globals_and_constants.csvFolderPath
    nowtime = datetime.now().strftime("%Y%m%d%H%M%S")
    csvFileName = f"{csvFolderPath}/outputCompass{nowtime}.csv"

 
    for j in range(70):
        
        for k in range(1):

            port = globals_and_constants.INIT_PORTS[0]
            globals_and_constants.set_value("port", port)
            try:
                scraper = GetListScraper(port, inputDicOri, nowPayNr,csvFileName)
                # listContent = scraper.listContent
                outputDic = scraper.outputDic.copy()
                scraper.detailsHrefs.clear()
                scraper.outputDic.clear()
                scraper.detalailsLink.clear()
                nowPayNr = scraper.nowPayNr
                maxPayNr = scraper.maxPayNr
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

    return True, "", outputList, csvFileName

if __name__ == "__main__":
    globals_and_constants._init()

    createNewFile()
    inputDicOri = {
        'id': 1, 
        'ENTITY': 'COMPASS', 
        'total_amount': 3000, 
        'monthly_repayment': 610, 
        'PURPOSE': 'Spese Familiari', 
        'ON_OFF': 1
    }
    getList(inputDicOri)
