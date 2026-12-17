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

import os
import sys
import numpy as np

from csvToolZ import get_csv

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
        errString = ""
        self.datadomeCodez = "null"
        self.inputDicOri = inputDicOri
        self.nowPayNr = nowPayNr
        self.csvFileName = csvFileName
        if sys.platform == 'win32':
            asyncio.set_event_loop_policy(asyncio.WindowsProactorEventLoopPolicy())
        try:
            asyncio.run(self.run(port))
        except:
            errString = f"fillFormError: {traceback.format_exc()}"
            raise BaseException(errString)



    def __del__(self):

        addLogFile("info_del", "__del__")

    async def set_slider_value(self, page, target_value):
        """点击设置滑块值"""
        try:
            await page.locator(".rc-slider-handle").wait_for(state="visible", timeout=10000)
            await asyncio.sleep(0.5)

            pos = await page.evaluate("""(target) => {
                const rail = document.querySelector('.rc-slider-rail');
                if (!rail) return null;

                const minVal = 1500;
                const maxVal = 30000;
                if (target < minVal) target = minVal;
                if (target > maxVal) target = maxVal;

                const percent = (target - minVal) / (maxVal - minVal);
                const rect = rail.getBoundingClientRect();
                const clampedPercent = Math.max(0.01, Math.min(0.995, percent));

                return {
                    x: rect.left + rect.width * clampedPercent,
                    y: rect.top + rect.height / 2
                };
            }""", target_value)

            if not pos:
                print("无法获取位置")
                return False

            x = pos.get('x')
            y = pos.get('y')

            if x is None or y is None:
                print(f"无法解析坐标: x={x}, y={y}")
                return False

            await page.mouse.click(x, y)
            await asyncio.sleep(5)
            return True

        except Exception as e:
            print(f"点击失败: {e}")
            import traceback
            traceback.print_exc()
            return False

    @task_retry(max_retry_count=5)
    async def fillForm(self):
        addLogFile("inputDicOri_fillForm", self.inputDicOri)
        '''
        {'id': 1, 'ENTITY': 'UNICREDIT', 'total_amount': 4000, 'ON_OFF': 1}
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

        try:
            await page.wait_for_load_state("networkidle", timeout=60000)
        except:
            pass

        altriImportiBtn = page.locator('//label[@for="amount_other-amount"]/..')
        await altriImportiBtn.click()

        total_amount_int = self.inputDicOri['total_amount']
        # total_amount_int = 30000
        addLogFile("total_amount_value", str(total_amount_int))
        await self.set_slider_value(page, total_amount_int)

        await asyncio.sleep(2)

        for n in range(5):
            decreaseBtn = page.locator('(//*[@aria-label="diminuisci importo rata"])[2]')
            await decreaseBtn.click()
            await asyncio.sleep(0.5)

        while True:
            while True:
                contentPSel = page.locator('(//p[contains(text(), "Annuncio pubblicitario con finalit")])[2]/..')
                await contentPSel.wait_for(state="visible", timeout=30000)
                contentPSelClassName = await contentPSel.get_attribute('class') or ""
                if "verticalpp_disclaimer__FhXEo verticalpp_opaque__H_HKE" not in contentPSelClassName:
                    break
                await asyncio.sleep(0.5)

            contentPText = await contentPSel.inner_text()
            await self.getDetails(contentPText)
            addLogFile("text_all", contentPText)

            increaseBtn = page.locator('(//*[@aria-label="aumenta importo rata"])[2]')
            increaseBtnAttrs = await increaseBtn.evaluate(
                "(elem) => Object.fromEntries([...elem.attributes].map(attr => [attr.name, attr.value]))"
            )
            addLogFile('attrs', increaseBtnAttrs)
            className = await increaseBtn.get_attribute('class') or ""
            if 'disabled' in className:
                break

            await increaseBtn.click()

        await asyncio.sleep(2)
        return


    async def getDetails(self, contentPText):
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
 
        TS01 = contentPText.split('prestito personale del valore di')[1].split(",00")[0].replace('.','').replace("?","").replace("€","").strip()
        TS17 = contentPText.split(',00 da restituire in')[1].split("rate mensili ognuna")[0].replace('.','').strip()
        TS35 = contentPText.split('importo totale dovuto dal consumatore')[1].split(". TAN")[0].replace('.','').replace("?","").replace("€","").strip()
        TS07 = contentPText.split('. TAN')[1].split("%")[0].replace('.','').strip()
        TS09 = contentPText.split('- TAEG')[1].split("%")[0].replace('.','').strip()
        TS20 = contentPText.split(', istruttoria')[1].split(", incasso rata")[0].replace('.','').replace("?","").replace("€","").strip()
        TS26 = contentPText.split(', incasso rata')[1].split("cad.")[0].replace('.','').replace("?","").replace("€","").strip()

        TS13 = contentPText.split('rate mensili ognuna di')[1].split(", importo totale dovuto ")[0].replace('.','').replace("?","").replace("€","").strip()


        outputDic["fetching_date"] = datetime.now().strftime("%Y-%m-%d")
        outputDic["id_input"] = self.inputDicOri['id']
        outputDic["rata_mensile"] = TS13
        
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
        get_csv(outputDic,self.csvFileName) 








    async def brInit(self, port):

        target_url = "https://www.santanderconsumer.it/prestito/santander"
            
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
    csvFolderPath = globals_and_constants.csvFolderPath
    nowtime = datetime.now().strftime("%Y%m%d%H%M%S")
    csvFileName = f"{csvFolderPath}/outputSantader{nowtime}.csv"

 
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
        'ENTITY': 'SANTANDER', 
        'total_amount': 18500, 
        'ON_OFF': 1
    }
    getList(inputDicOri)
