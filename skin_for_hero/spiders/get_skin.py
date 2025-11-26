import scrapy
import random
import os
from scrapy import Request
from scrapy.http import HtmlResponse
from scrapy.exceptions import CloseSpider
from skin_for_hero.items import SkinForHeroItem
from ..settings import BASE_STORAGE_PATH,DEFAULT_HEADERS,ua_pools
class GetSkinSpider(scrapy.Spider):
    name = "get_skin"
    

    def __init__(self):#初始化入口
        self.hero = input("输入英雄称号")   #要查找的英雄
        self.start_urls = ["https://splash.buguoguo.cn/"]
        self.allowed_domains = ["splash.buguoguo.cn","communitydragon.buguoguo.cn"]
        # self.folder_path = f"D:\\02_ELPKM_文档\\相册\\{self.hero}"#初始化保存位置
        self.folder_path = os.path.join(BASE_STORAGE_PATH,self.hero)#初始化保存位置
        self.check_folder_empty()
        os.makedirs(self.folder_path, exist_ok=True)
        

    def check_folder_empty(self):
        if os.path.exists(self.folder_path):
            if any(os.scandir(self.folder_path)):
                print(f"{self.hero}已有对应文件夹")
                raise CloseSpider(f"找找文件夹吧，应该有")
            else:
                print(f"已有{self.hero}皮肤夹但为空，自动继续下载")
        else:
            print("开始下载")

    def parse(self, response:HtmlResponse):
        target_url = response.xpath(f'//a[.//span//img[@alt="{self.hero}"]]/@href').get()
        # target_url = response.css(f'a:has(span img[alt="{self.hero}"])::attr(href)').get()  #找到这个英雄的所有皮肤入口url
        target_url1 = response.urljoin(target_url)     #拼接好这个url
        yield Request(url = target_url1,callback=self.parse2)   #弹出一个request请求，这个请求的response用parse2函数处理


    def parse2(self,response: HtmlResponse):
        all_skins = response.css('div.styles_grid__Th2O3 > a')    #这个英雄的所有皮肤的链接都在这个a里（a有很多兄弟）
        for one_skin in all_skins:  #针对每一个皮肤
            target_url = one_skin.css('::attr(href)').get()#获取这个皮肤的url
            target_url1 = response.urljoin(target_url)#把url拼好给你
            skin_name = one_skin.css('span img::attr(alt)').get()#获取这个皮肤的名字，未来作为图片的名字
            file_name = f'{skin_name}.jpg'#结合jpg拼好完整名字
            target_file = os.path.join(self.folder_path,file_name)#用高级工具拼好文件的完整路径
            yield Request(url=target_url1,callback=lambda response,fp=target_file:self.parse3(response,fp))#留住那个完整名字，给parse3
            #也可以这么写，但是需要from functools import partial
            #yield Request(url=target_url1, callback=partial(self.parse3, fp=target_file))


    def parse3(self,response:HtmlResponse,filepath):
        last_url = response.css('body link::attr(href)').get()#这个才是真的获取图片地址！
        headers = DEFAULT_HEADERS.copy()#用copy防止修改了DEFAULT_HEADERS本身！
        headers['User-Agent'] = random.choice(ua_pools)
        headers['Referer'] = response.url
        yield Request(url=last_url,callback=lambda response,fp=filepath:self.parse4(response,fp),headers=headers)#传给parse4



    def parse4(self,response:HtmlResponse,filepath):
        with open(filepath,'wb') as f:
            f.write(response.body)#真正的下载