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
import base64
from image_to_text import image_to_text

from csvToolZ import get_csv

import os
import sys
import numpy as np
# from ocr_italian import recognize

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
    detalailsLink = []

    isFirstGetList = True
    detailsHrefs = []
    outputDic ={}
    detailsHrefs.clear()
    outputDic.clear()
    detalailsLink.clear()
    csvFileName = ""

    @task_retry(max_retry_count=2)
    def __init__(self, port, inputDicOri,csvFileName):
        errString = ""
        self.datadomeCodez = "null"
        self.inputDicOri = inputDicOri
        self.csvFileName = csvFileName

        self.datadomeCodez = "null"
        self.inputDicOri = inputDicOri
        # self.personDataOri = personDataOri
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


    async def set_slider_value(self, page, slider_id, target_value):
        """设置滑块值 - 从0%逐步增加"""
        addLogFile("info", f"set_slider_value begin.... 目标: {target_value}")

        try:
            selector = f'input#{slider_id}'

            await page.wait_for_selector(selector, timeout=10000)
            await asyncio.sleep(1)

            slider = page.locator(selector)

            # 获取范围
            min_val = int((await slider.get_attribute('aria-valuemin')).replace('.', ''))
            max_val = int((await slider.get_attribute('aria-valuemax')).replace('.', ''))

            addLogFile("info", f"范围: {min_val} - {max_val}")

            addLogFile('info', f"{target_value} > {max_val},")

            if target_value > max_val:
                addLogFile('err_info', f"target_value > max_val: {target_value} > {max_val}", True)
                return False

            # 验证目标值
            if target_value < min_val:
                target_value = min_val

            if target_value > max_val:
                target_value = max_val

            # 获取滑块物理范围
            slider_min = int(await slider.get_attribute('min'))
            slider_max = int(await slider.get_attribute('max'))

            # 先归零
            addLogFile("info", "🔄 先归零...")

            await page.evaluate("""({slider_id, value}) => {
                const slider = document.getElementById(slider_id);
                if (!slider) return;

                slider.value = value;
                slider.dispatchEvent(new Event('input', { bubbles: true }));
                slider.dispatchEvent(new Event('change', { bubbles: true }));
            }""", {
                "slider_id": slider_id,
                "value": str(slider_min)
            })

            await asyncio.sleep(0.5)

            # 从 1% 到 200%
            addLogFile("info", "🔄 从 1% 逐步增加...")

            for i in range(1, 201):

                # 计算当前百分比对应的滑块值
                percent = i / 100

                current_slider_value = round(
                    slider_min + (slider_max - slider_min) * min(percent, 1.0)
                )

                # 设置滑块值
                await page.evaluate("""({slider_id, value}) => {
                    const slider = document.getElementById(slider_id);
                    if (!slider) return;

                    slider.value = value;
                    slider.dispatchEvent(new Event('input', { bubbles: true }));
                    slider.dispatchEvent(new Event('change', { bubbles: true }));
                }""", {
                    "slider_id": slider_id,
                    "value": str(current_slider_value)
                })

                await asyncio.sleep(0.05)

                # 获取当前 valuenow
                current_value_str = await slider.get_attribute('aria-valuenow')
                current_value = int(current_value_str.replace('.', ''))

                # 每10步打印一次
                if i % 10 == 0 or i == 1:
                    addLogFile("info", f"  {i}%: 当前值={current_value}")

                # 如果达到目标值，停止
                if current_value >= target_value:
                    addLogFile(
                        "info",
                        f"✅ 达到目标: {current_value} >= {target_value} (在 {i}% 位置)"
                    )
                    break

            # 最终验证
            final_value_str = await slider.get_attribute('aria-valuenow')
            final_value = int(final_value_str.replace('.', ''))

            addLogFile("info", f"✅ 设置完成: {final_value}")

            return True

        except Exception as e:
            addLogFile('err_info', traceback.format_exc(), True)
            return False

    '''
    async def set_slider_value(self, page, slider_id, target_value):
        """设置滑块值 - 从0%逐步增加"""
        addLogFile("info", f"set_slider_value begin.... 目标: {target_value}")
        try:
            await page.wait_for(f'input#{slider_id}', timeout=10)
            await asyncio.sleep(1)
            
            slider = await page.find(f'input#{slider_id}')
            
            # 获取范围
            min_val = int(slider.attrs['aria-valuemin'].replace('.',''))
            max_val = int(slider.attrs['aria-valuemax'].replace('.',''))
            
            addLogFile("info", f"范围: {min_val} - {max_val}")
            
            addLogFile('info',f"{target_value} > {max_val},")
            if target_value > max_val:
                addLogFile('err_info',f"target_value > max_val: {target_value} > {max_val}", True)
                return False
            

            # 验证目标值
            if target_value < min_val:
                target_value = min_val
            if target_value > max_val:
                target_value = max_val
            
            # 获取滑块物理范围
            slider_min = int(slider.attrs['min'])
            slider_max = int(slider.attrs['max'])

                        # 先归零
            addLogFile("info", "🔄 先归零...")
            await page.evaluate(f"""
                (function() {{
                    const slider = document.getElementById('{slider_id}');
                    if (!slider) return;
                    
                    slider.value = {slider_min};
                    slider.dispatchEvent(new Event('input', {{ bubbles: true }}));
                    slider.dispatchEvent(new Event('change', {{ bubbles: true }}));
                }})()
            """)
            
            await asyncio.sleep(0.5)
            
            # 从 1% 到 200%
            addLogFile("info", f"🔄 从 1% 逐步增加...")
            
            for i in range(1, 201):  # 1% 到 200%
                # 计算当前百分比对应的滑块值
                percent = i / 100  # 1% = 0.01, 200% = 2.0
                current_slider_value = round(slider_min + (slider_max - slider_min) * min(percent, 1.0))
                
                # 设置滑块值
                await page.evaluate(f"""
                    (function() {{
                        const slider = document.getElementById('{slider_id}');
                        if (!slider) return;
                        
                        slider.value = {current_slider_value};
                        slider.dispatchEvent(new Event('input', {{ bubbles: true }}));
                        slider.dispatchEvent(new Event('change', {{ bubbles: true }}));
                    }})()
                """)
                
                await asyncio.sleep(0.05)
                
                # 获取当前 valuenow
                slider = await page.find(f'input#{slider_id}')
                current_value = int(slider.attrs['aria-valuenow'].replace('.',''))
                
                # 每10步打印一次
                if i % 10 == 0 or i == 1:
                    addLogFile("info", f"  {i}%: 当前值={current_value}")
                
                # 如果达到目标值，停止
                if current_value >= target_value:
                    addLogFile("info", f"✅ 达到目标: {current_value} >= {target_value} (在 {i}% 位置)")
                    break
            
            # 最终验证
            slider = await page.find(f'input#{slider_id}')
            final_value = int(slider.attrs['aria-valuenow'].replace('.',''))
            addLogFile("info", f"✅ 设置完成: {final_value}")
            return True
            
        except Exception as e:
            addLogFile('err_info', traceback.format_exc(), True)
            return False

    '''

    #@task_retry(max_retry_count=1)
    async def fillForm(self):

        addLogFile("inputDicOri_fillForm", self.inputDicOri)

        '''
        {'id': 2, 'ENTITY': 'AGOS', 'total_amount': 1000,
        'duration': 24, 'ON_OFF': 1}
        '''

        page = self.page

        if page is None:
            raise Exception("page is None")

        await page.wait_for_load_state("load")

        try:
            acceptCookieBtn = page.locator(
                'xpath=//button/span[contains(text(),"Accetta tutti i cookie")]'
            )

            if await acceptCookieBtn.count() > 0:
                await acceptCookieBtn.click(timeout=5000)
                await asyncio.sleep(1)

        except:
            pass

        await asyncio.sleep(2)

        total_amount_int = int(self.inputDicOri['total_amount'])

        addLogFile('info', " begin set_slider_value total_amount")

        statea = await self.set_slider_value(
            page, 'range-slider-amount', total_amount_int
        )

        if not statea:
            raise Exception('statea1 is false')

        await asyncio.sleep(5)

        durationint = int(self.inputDicOri['duration'])

        statea = await self.set_slider_value(
            page, 'range-slider-rate', durationint
        )

        if not statea:
            raise Exception('statea2 is false')

        await asyncio.sleep(2)

        submitBtn = page.locator('a#btn-goto-form')

        # 点击后可能打开新标签页
        async with page.context.expect_page(timeout=30000) as new_page_info:
            await submitBtn.click()

        page = await new_page_info.value

        await page.wait_for_load_state("load")

        self.page = page

        btn_stampa_secci = page.locator('a#stampa-secci')

        try:
            await btn_stampa_secci.wait_for(
                state="visible",
                timeout=30000
            )

            await btn_stampa_secci.click()

        except Exception:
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

        await asyncio.sleep(5)
        img_elements = page.locator('//div[@id="img-secci"]/img')
        await img_elements.first.wait_for(state="attached", timeout=60000)
        img_count = await img_elements.count()
        addLogFile('img_elements', img_count)

        for i in range(img_count):
            elem = img_elements.nth(i)
            img_src = await elem.get_attribute('src')

            if img_src and img_src.startswith('data:image'):
                header, encoded = img_src.split(',', 1)
                img_data = base64.b64decode(encoded)

                if i in [0, 1, 2]:
                    image_path = f'image_{i}.png'
                    with open(image_path, 'wb') as f:
                        f.write(img_data)

                    text = await asyncio.to_thread(image_to_text, image_path)
                    addLogFile(f'image_{i}.png', text)

                    try:
                        if i == 0:
                            TS01 = text.split("Importo totale del credito")[1]\
                                .split(",00")[0]\
                                .replace('\n', ' ').replace('Euro', "")\
                                .replace('.', '').strip()
                            addLogFile("TS01", TS01)

                            TS35 = text.split("Importo totale dovuto (da pagare) dal consumatore")[1]\
                                .split("Si tratta dell'importo del")[0]\
                                .replace('\n', ' ').replace('Euro', "")\
                                .replace('.', '').strip()
                            addLogFile("TS35", TS35)

                            TS07 = text.split("Tasso di interesse (debitore) o (se applicabile) tassi di interesse (debitori)")[1]\
                                .split("diversi che si applicano al contratto di credito")[0]\
                                .replace('TAN', '').replace('%', '')\
                                .replace('\n', ' ').strip()
                            addLogFile("TS07", TS07)

                            TS09 = text.split("Tasso annuo effettivo globale (TAEG)")[1]\
                                .split("Si tratta del costo totale")[0]\
                                .replace('TAEG', '').replace('%', '')\
                                .replace('\n', ' ').strip()
                            addLogFile("TS09", TS09)

                        if i == 1:
                            TS13 = text.split("Importo Rata")[1]\
                                .split("Numero Rate")[0]\
                                .replace('\n', ' ').replace('Euro', "")\
                                .replace('.', '').strip()
                            if int(TS01) < 1000:
                                raise Exception("TS01 < 1000")
                            addLogFile("TS13", TS13)

                            TS17 = text.split("Numero Rate")[1]\
                                .split("Periodicita' Mensile")[0]\
                                .replace('\n', ' ').strip()
                            addLogFile("TS17", TS17)

                        if i == 2:
                            TS23 = text.split("Spesa mensile gestione pratica")[1]\
                                .split("Imposta")[0]\
                                .replace('\n', ' ').replace('Euro', "")\
                                .replace('.', '').strip()
                            addLogFile("TS23", TS23)

                            TS20 = text.split("Costi attivita' istruttoria")[1]\
                                .split("\n")[2]\
                                .replace('\n', ' ').replace('Euro', "")\
                                .replace('.', '').strip()
                            if len(TS20) > 10:
                                TS20 = None
                            addLogFile("TS20", TS20)

                    except:
                        if i == 0:
                            TS01 = text.split("Importo totale del credito")[1]\
                                .split(",00")[0]\
                                .replace('\n', ' ').replace('Euro', "")\
                                .replace('.', '').strip()
                            addLogFile("TS01", TS01)

                            TS13 = text.split("Importo Rata")[1]\
                                .split("Numero Rate")[0]\
                                .replace('\n', ' ').replace('Euro', "")\
                                .replace('.', '').strip()
                            if int(TS01) < 1000:
                                raise Exception("TS01 < 1000")
                            addLogFile("TS13", TS13)

                            TS17 = text.split("Numero Rate")[1]\
                                .split("Periodicita' Mensile")[0]\
                                .replace('\n', ' ').strip()
                            addLogFile("TS17", TS17)

                            TS35 = text.split("Importo totale dovuto dal consumatore")[1]\
                                .split("Importo del capitale preso")[0]\
                                .replace('\n', ' ').replace('Euro', "")\
                                .replace('.', '').strip()
                            addLogFile("TS35", TS35)

                            TS07 = text.split("Tasso di interesse o (se applicabile) tassi di interesse diversi che si applicano")[1]\
                                .split("al contratto di credito")[0]\
                                .replace('TAN', '').replace('%', '')\
                                .replace('\n', ' ').strip()
                            addLogFile("TS07", TS07)

                            TS09 = text.split("Tasso annuo effettivo globale (TAEG)")[1]\
                                .split("Costo totale del credito espresso in percentuale")[0]\
                                .replace('TAEG', '').replace('%', '')\
                                .replace('\n', ' ').strip()
                            addLogFile("TS09", TS09)

                        if i == 1:
                            TS23 = text.split("Spesa mensile gestione pratica")[1]\
                                .split("Imposta")[0]\
                                .replace('\n', ' ').replace('Euro', "")\
                                .replace('.', '').strip()
                            addLogFile("TS23", TS23)

                            TS20 = text.split("Costi attivita' istruttoria")[1]\
                                .split("\n")[2]\
                                .replace('\n', ' ').replace('Euro', "")\
                                .replace('.', '').strip()
                            if len(TS20) > 10:
                                TS20 = None
                            addLogFile("TS20", TS20)

        outputDic["fetching_date"] = datetime.now().strftime("%Y-%m-%d")
        outputDic["id_input"] = self.inputDicOri['id']
        outputDic["rata_mensile"] = TS13.replace('.', '')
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
        target_url = f"https://www.agos.it/"
            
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

        await asyncio.sleep(1)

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


def getList(inputDicOri, csvFileName):
    errString = ""
    addLogFile("inputDicOri", inputDicOri)
    globals_and_constants.set_value("accept-la", "it-it")
    isStateOk = False
    outputDic = {}
    outputDic.clear()
    for k in range(5):

        port = globals_and_constants.INIT_PORTS[0]
        globals_and_constants.set_value("port", port)
        try:
            scraper = GetListScraper(port, inputDicOri,csvFileName)
            # listContent = scraper.listContent
            outputDic = scraper.outputDic.copy()
            scraper.detailsHrefs.clear()
            scraper.outputDic.clear()
            scraper.detalailsLink.clear()

            isStateOk = True
            del scraper
            break
        except:
            errString = f"fillFormError: {traceback.format_exc()}"
            addLogFile("errGetList", errString)
            continue
    if not isStateOk:
        raise Exception(errString)
    return True, "", outputDic
