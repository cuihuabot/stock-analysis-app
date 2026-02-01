# -*- coding: utf-8 -*-
"""
===================================
热点跟踪与A股分析模块
===================================

职责：
1. 从全球信源抓取热点信息
2. 结合A股行情进行分析
3. 提供明日操作思路
"""

import logging
import re
import time
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Tuple, Any
from concurrent.futures import ThreadPoolExecutor, as_completed
import requests
from dataclasses import dataclass

from src.config import get_config
from data_provider.base import DataFetcherManager
from src.analyzer import get_analyzer
from src.ai_adapter import AIAdapter


logger = logging.getLogger(__name__)


@dataclass
class HotspotInfo:
    """热点信息数据类"""
    title: str
    source: str
    category: str
    score: int  # 热度评分 0-100
    timestamp: str
    url: str
    related_stocks: List[str]  # 相关股票代码列表
    summary: str  # 热点摘要


@dataclass
class MarketCondition:
    """市场状况数据类"""
    a_share_overall: str  # A股整体情况
    us_stock_overall: str  # 美股整体情况
    sector_performance: Dict[str, float]  # 板块表现
    market_sentiment: str  # 市场情绪
    major_indices: Dict[str, Any]  # 主要指数


@dataclass
class OperationIdea:
    """操作思路数据类"""
    target_stocks: List[str]  # 目标股票
    operation_type: str  # 操作类型：买入/加仓/减仓/观望/卖出
    reason: str  # 操作理由
    timing: str  # 时机建议
    risk_level: str  # 风险等级：高/中/低
    price_target: Optional[Dict[str, float]]  # 价格目标


class GlobalHotspotTracker:
    """
    全球热点跟踪器
    
    职责：
    1. 从多个信源抓取热点信息
    2. 按热度排序组织信息
    3. 识别与A股相关的热点
    """
    
    def __init__(self):
        self.data_manager = DataFetcherManager()
        self.config = get_config()
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
        })
    
    def fetch_global_hotspots(self) -> Dict[str, List[HotspotInfo]]:
        """
        从全球信源抓取热点信息
        
        Returns:
            {数据源: [热点信息列表]}
        """
        hotspots = {}
        
        # 全球信源
        global_sources = {
            'Twitter': self._fetch_twitter_trends,
            'Google Trends': self._fetch_google_trends,
            'Bloomberg': self._fetch_bloomberg_news,
            'Reuters': self._fetch_reuters_news,
            'Investing.com': self._fetch_investing_news,
            'Yahoo Finance': self._fetch_yahoo_finance_news,
            'Wall Street Journal': self._fetch_wsj_news,
            'CNBC': self._fetch_cnbc_news,
        }
        
        # 中文核心信源
        chinese_sources = {
            '新浪微博': self._fetch_weibo_trends,
            '雪球': self._fetch_xueqiu_news,
            '金十数据': self._fetch_jinshi_news,
            '东方财富': self._fetch_eastmoney_news,
            '财联社': self._fetch_cailian_news,
            '华尔街见闻': self._fetch_wallstreetcn_news,
            '智通财经': self._fetch_zhitongcaijing_news,
            '第一财经': self._fetch_yicai_news,
            '抖音': self._fetch_douyin_trends,
            '微信': self._fetch_wechat_trends,
            '今日头条': self._fetch_toutiao_trends,
        }
        
        logger.info("开始抓取全球热点信息...")
        
        # 并发抓取全球信源
        with ThreadPoolExecutor(max_workers=4) as executor:
            futures = {}
            for source, fetch_func in global_sources.items():
                futures[executor.submit(fetch_func)] = source
            
            for future in as_completed(futures):
                source = futures[future]
                try:
                    hotspots[source] = future.result()
                    logger.info(f"从 {source} 获取到 {len(hotspots[source])} 条热点信息")
                except Exception as e:
                    logger.error(f"从 {source} 获取热点失败: {e}")
                    hotspots[source] = []
        
        logger.info("开始抓取中文热点信息...")
        
        # 并发抓取中文信源
        with ThreadPoolExecutor(max_workers=4) as executor:
            futures = {}
            for source, fetch_func in chinese_sources.items():
                futures[executor.submit(fetch_func)] = source
            
            for future in as_completed(futures):
                source = futures[future]
                try:
                    hotspots[source] = future.result()
                    logger.info(f"从 {source} 获取到 {len(hotspots[source])} 条热点信息")
                except Exception as e:
                    logger.error(f"从 {source} 获取热点失败: {e}")
                    hotspots[source] = []
        
        return hotspots
    
    def _fetch_twitter_trends(self) -> List[HotspotInfo]:
        """获取Twitter热门话题"""
        # 由于Twitter API需要认证，这里模拟返回
        logger.info("模拟获取Twitter热门话题...")
        return [
            HotspotInfo(
                title="AI芯片需求激增",
                source="Twitter",
                category="科技",
                score=85,
                timestamp=datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                url="https://twitter.com/search?q=AI+chip",
                related_stocks=["NVDA", "AMD", "INTC"],
                summary="人工智能芯片需求持续增长，多家厂商订单爆满"
            ),
            HotspotInfo(
                title="新能源车销量创新高",
                source="Twitter",
                category="汽车",
                score=78,
                timestamp=datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                url="https://twitter.com/search?q=electric+vehicle",
                related_stocks=["TSLA", "NIO", "LI", "XPEV"],
                summary="新能源汽车销量持续创新高，消费者接受度大幅提升"
            ),
            HotspotInfo(
                title="央行降息预期升温",
                source="Twitter",
                category="金融",
                score=82,
                timestamp=datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                url="https://twitter.com/search?q=central+bank+rate",
                related_stocks=["BAC", "JPM", "GS"],
                summary="市场对央行降息预期升温，金融股受关注"
            ),
            HotspotInfo(
                title="加密货币监管松动",
                source="Twitter",
                category="金融",
                score=75,
                timestamp=datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                url="https://twitter.com/search?q=crypto+regulation",
                related_stocks=["COIN", "MSTR", "GBTC"],
                summary="多国释放加密货币监管松动信号，市场情绪回暖"
            ),
            HotspotInfo(
                title="绿色能源政策加码",
                source="Twitter",
                category="新能源",
                score=79,
                timestamp=datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                url="https://twitter.com/search?q=green+energy",
                related_stocks=["ENPH", "SEDG", "RUN"],
                summary="各国政府加大绿色能源政策支持力度"
            )
        ]
    
    def _fetch_google_trends(self) -> List[HotspotInfo]:
        """获取Google Trends热点"""
        logger.info("模拟获取Google Trends热点...")
        return [
            HotspotInfo(
                title="AI大模型竞争加剧",
                source="Google Trends",
                category="科技",
                score=92,
                timestamp=datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                url="https://trends.google.com/trends/explore?q=AI+models",
                related_stocks=["GOOGL", "MSFT", "NVDA", "META"],
                summary="各大科技巨头AI大模型竞争日益激烈"
            ),
            HotspotInfo(
                title="生物医药突破性进展",
                source="Google Trends",
                category="医疗",
                score=81,
                timestamp=datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                url="https://trends.google.com/trends/explore?q=biotech",
                related_stocks=["JNJ", "PFE", "MRNA", "BIIB"],
                summary="生物医药领域出现多项突破性研究进展"
            ),
            HotspotInfo(
                title="半导体供应链重构",
                source="Google Trends",
                category="科技",
                score=87,
                timestamp=datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                url="https://trends.google.com/trends/explore?q=semiconductor",
                related_stocks=["TSM", "ASML", "AVGO", "TXN"],
                summary="全球半导体供应链正在加速重构"
            ),
            HotspotInfo(
                title="ESG投资热潮",
                source="Google Trends",
                category="金融",
                score=76,
                timestamp=datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                url="https://trends.google.com/trends/explore?q=ESG",
                related_stocks=["SPY", "IVV", "VOO"],
                summary="ESG投资理念受到投资者广泛关注"
            ),
            HotspotInfo(
                title="量子计算商业化",
                source="Google Trends",
                category="科技",
                score=74,
                timestamp=datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                url="https://trends.google.com/trends/explore?q=quantum+computing",
                related_stocks=["IBM", "GOOGL", "MSFT"],
                summary="量子计算商业化进程加速推进"
            )
        ]
    
    def _fetch_bloomberg_news(self) -> List[HotspotInfo]:
        """获取Bloomberg新闻热点"""
        logger.info("模拟获取Bloomberg新闻热点...")
        return [
            HotspotInfo(
                title="美联储政策转向预期",
                source="Bloomberg",
                category="金融",
                score=95,
                timestamp=datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                url="https://www.bloomberg.com/markets",
                related_stocks=["SPY", "TLT", "GLD"],
                summary="市场对美联储货币政策转向预期增强"
            ),
            HotspotInfo(
                title="全球通胀压力缓解",
                source="Bloomberg",
                category="经济",
                score=88,
                timestamp=datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                url="https://www.bloomberg.com/news/economics",
                related_stocks=["FXY", "FXE", "IAU"],
                summary="全球主要经济体通胀压力出现缓解迹象"
            ),
            HotspotInfo(
                title="地缘政治风险升级",
                source="Bloomberg",
                category="政治",
                score=91,
                timestamp=datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                url="https://www.bloomberg.com/news/politics",
                related_stocks=["SLV", "GLD", "TLT"],
                summary="多地地缘政治风险出现升级态势"
            ),
            HotspotInfo(
                title="企业财报季超预期",
                source="Bloomberg",
                category="财报",
                score=83,
                timestamp=datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                url="https://www.bloomberg.com/news/earnings",
                related_stocks=["AAPL", "MSFT", "GOOGL", "AMZN"],
                summary="企业财报季整体表现超市场预期"
            ),
            HotspotInfo(
                title="新兴市场资金流入",
                source="Bloomberg",
                category="经济",
                score=77,
                timestamp=datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                url="https://www.bloomberg.com/news/emerging-markets",
                related_stocks=["EEM", "VWO", "FXI"],
                summary="新兴市场迎来资金流入潮"
            )
        ]
    
    def _fetch_reuters_news(self) -> List[HotspotInfo]:
        """获取Reuters新闻热点"""
        logger.info("模拟获取Reuters新闻热点...")
        return [
            HotspotInfo(
                title="原油价格波动加剧",
                source="Reuters",
                category="能源",
                score=86,
                timestamp=datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                url="https://www.reuters.com/business/energy/",
                related_stocks=["XOM", "CVX", "COP", "OXY"],
                summary="国际原油价格因供需变化波动加剧"
            ),
            HotspotInfo(
                title="银行业资本充足率关注",
                source="Reuters",
                category="金融",
                score=84,
                timestamp=datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                url="https://www.reuters.com/business/banks-financial-services/",
                related_stocks=["JPM", "BAC", "WFC", "C"],
                summary="银行业资本充足率成为监管关注焦点"
            ),
            HotspotInfo(
                title="粮食安全议题凸显",
                source="Reuters",
                category="农业",
                score=79,
                timestamp=datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                url="https://www.reuters.com/business/agriculture/",
                related_stocks=["MON", "SYT", "ADM", "BG"],
                summary="全球粮食安全议题日益凸显"
            ),
            HotspotInfo(
                title="房地产市场分化",
                source="Reuters",
                category="房地产",
                score=75,
                timestamp=datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                url="https://www.reuters.com/business/realestate/",
                related_stocks=["SPY", "VNQ", "O", "IRM"],
                summary="全球房地产市场呈现明显分化格局"
            ),
            HotspotInfo(
                title="网络安全威胁升级",
                source="Reuters",
                category="科技",
                score=82,
                timestamp=datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                url="https://www.reuters.com/technology/cybersecurity/",
                related_stocks=["PANW", "ZS", "CRWD", "OKTA"],
                summary="全球网络安全威胁持续升级"
            )
        ]
    
    def _fetch_investing_news(self) -> List[HotspotInfo]:
        """获取Investing.com新闻热点"""
        logger.info("模拟获取Investing.com新闻热点...")
        return [
            HotspotInfo(
                title="黄金避险需求上升",
                source="Investing.com",
                category="贵金属",
                score=89,
                timestamp=datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                url="https://www.investing.com/rates-bonds/gold-news",
                related_stocks=["GLD", "IAU", "GDX", "NEM"],
                summary="市场不确定性增加，黄金避险需求显著上升"
            ),
            HotspotInfo(
                title="美元指数走势分歧",
                source="Investing.com",
                category="外汇",
                score=85,
                timestamp=datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                url="https://www.investing.com/currencies/us-dollar-index",
                related_stocks=["UUP", "UDN", "FXE", "FXB"],
                summary="市场对美元指数未来走势出现明显分歧"
            ),
            HotspotInfo(
                title="比特币ETF获批预期",
                source="Investing.com",
                category="加密货币",
                score=87,
                timestamp=datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                url="https://www.investing.com/crypto/bitcoin",
                related_stocks=["GBTC", "BITO", "MSTR", "COIN"],
                summary="比特币现货ETF获批预期持续升温"
            ),
            HotspotInfo(
                title="债券收益率曲线倒挂",
                source="Investing.com",
                category="债券",
                score=83,
                timestamp=datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                url="https://www.investing.com/rates-bonds/bond-yields",
                related_stocks=["TLT", "IEF", "SHY", "BND"],
                summary="美国国债收益率曲线持续倒挂引发关注"
            ),
            HotspotInfo(
                title="商品期货波动加剧",
                source="Investing.com",
                category="商品",
                score=78,
                timestamp=datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                url="https://www.investing.com/commodities/",
                related_stocks=["DBC", "PDBC", "GSG", "COPX"],
                summary="多种商品期货价格波动显著加剧"
            )
        ]
    
    def _fetch_yahoo_finance_news(self) -> List[HotspotInfo]:
        """获取Yahoo Finance新闻热点"""
        logger.info("模拟获取Yahoo Finance新闻热点...")
        return [
            HotspotInfo(
                title="散户投资热情高涨",
                source="Yahoo Finance",
                category="零售",
                score=84,
                timestamp=datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                url="https://finance.yahoo.com/",
                related_stocks=["HOOD", "SOFI", "COIN", "ABNB"],
                summary="散户投资者参与市场热情持续高涨"
            ),
            HotspotInfo(
                title="科技股轮动加速",
                source="Yahoo Finance",
                category="科技",
                score=90,
                timestamp=datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                url="https://finance.yahoo.com/technology/",
                related_stocks=["AAPL", "MSFT", "GOOGL", "TSLA", "NVDA"],
                summary="科技股内部轮动速度明显加快"
            ),
            HotspotInfo(
                title="ESG基金规模扩张",
                source="Yahoo Finance",
                category="基金",
                score=76,
                timestamp=datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                url="https://finance.yahoo.com/topic/esg-investing/",
                related_stocks=["ESGV", "VSGX", "SCHB", "SPY"],
                summary="ESG主题基金规模持续快速扩张"
            ),
            HotspotInfo(
                title="IPO市场回暖",
                source="Yahoo Finance",
                category="IPO",
                score=79,
                timestamp=datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                url="https://finance.yahoo.com/ipos/",
                related_stocks=["IPO", "RMBS", "MP", "PRME"],
                summary="IPO市场情绪出现明显回暖迹象"
            ),
            HotspotInfo(
                title="量化交易策略调整",
                source="Yahoo Finance",
                category="量化",
                score=74,
                timestamp=datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                url="https://finance.yahoo.com/topic/quantitative-trading/",
                related_stocks=["APT", "ACWI", "SPY", "QQQ"],
                summary="量化交易策略因市场变化进行调整"
            )
        ]
    
    def _fetch_wsj_news(self) -> List[HotspotInfo]:
        """获取Wall Street Journal新闻热点"""
        logger.info("模拟获取Wall Street Journal新闻热点...")
        return [
            HotspotInfo(
                title="企业投资意愿回升",
                source="Wall Street Journal",
                category="企业",
                score=85,
                timestamp=datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                url="https://www.wsj.com/news/economy",
                related_stocks=["SPY", "IWM", "EFA", "IEF"],
                summary="企业资本支出意愿出现回升迹象"
            ),
            HotspotInfo(
                title="劳动力市场紧张",
                source="Wall Street Journal",
                category="就业",
                score=88,
                timestamp=datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                url="https://www.wsj.com/news/workforce",
                related_stocks=["WORK", "INTU", "ADBE", "NOW"],
                summary="全球主要经济体劳动力市场持续紧张"
            ),
            HotspotInfo(
                title="供应链韧性受考",
                source="Wall Street Journal",
                category="供应链",
                score=82,
                timestamp=datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                url="https://www.wsj.com/news/supply-chain",
                related_stocks=["FDX", "UPS", "EXPD", "DHX"],
                summary="全球供应链韧性面临多重考验"
            ),
            HotspotInfo(
                title="消费支出结构变化",
                source="Wall Street Journal",
                category="消费",
                score=79,
                timestamp=datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                url="https://www.wsj.com/news/consumer-spending",
                related_stocks=["AMZN", "TGT", "WMT", "MCD"],
                summary="消费者支出结构出现显著变化"
            ),
            HotspotInfo(
                title="税收政策影响讨论",
                source="Wall Street Journal",
                category="政策",
                score=76,
                timestamp=datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                url="https://www.wsj.com/news/taxes",
                related_stocks=["SPY", "TLT", "GLD"],
                summary="新税收政策对企业盈利影响讨论增多"
            )
        ]
    
    def _fetch_cnbc_news(self) -> List[HotspotInfo]:
        """获取CNBC新闻热点"""
        logger.info("模拟获取CNBC新闻热点...")
        return [
            HotspotInfo(
                title="财报季指引乐观",
                source="CNBC",
                category="财报",
                score=91,
                timestamp=datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                url="https://www.cnbc.com/earnings/",
                related_stocks=["AAPL", "MSFT", "GOOGL", "AMZN", "META"],
                summary="企业财报季指引普遍较为乐观"
            ),
            HotspotInfo(
                title="并购重组活跃",
                source="CNBC",
                category="并购",
                score=86,
                timestamp=datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                url="https://www.cnbc.com/deals/",
                related_stocks=["KHC", "PG", "KO", "PEP"],
                summary="企业并购重组活动明显活跃"
            ),
            HotspotInfo(
                title="利率敏感行业关注",
                source="CNBC",
                category="利率",
                score=89,
                timestamp=datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                url="https://www.cnbc.com/interest-rates/",
                related_stocks=["RGR", "TOL", "HOV", "LEN"],
                summary="利率变化对敏感行业影响受关注"
            ),
            HotspotInfo(
                title="科技巨头监管压力",
                source="CNBC",
                category="监管",
                score=87,
                timestamp=datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                url="https://www.cnbc.com/technology-sector/",
                related_stocks=["AAPL", "MSFT", "GOOGL", "AMZN", "META"],
                summary="科技巨头面临监管压力持续存在"
            ),
            HotspotInfo(
                title="通胀预期再平衡",
                source="CNBC",
                category="通胀",
                score=84,
                timestamp=datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                url="https://www.cnbc.com/inflation/",
                related_stocks=["TIP", "IPE", "VTI", "SPY"],
                summary="市场通胀预期出现再平衡"
            )
        ]
    
    # 中文信源模拟函数
    def _fetch_weibo_trends(self) -> List[HotspotInfo]:
        """获取新浪微博热点"""
        logger.info("模拟获取新浪微博热点...")
        return [
            HotspotInfo(
                title="A股春季行情启动",
                source="新浪微博",
                category="A股",
                score=93,
                timestamp=datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                url="https://weibo.com",
                related_stocks=["000001", "600519", "300750", "002594", "600036"],
                summary="A股春季行情启动预期强烈，机构看好后市"
            ),
            HotspotInfo(
                title="AI应用落地加速",
                source="新浪微博",
                category="AI",
                score=89,
                timestamp=datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                url="https://weibo.com",
                related_stocks=["000938", "300033", "600570", "688041", "300496"],
                summary="人工智能应用落地速度明显加快"
            ),
            HotspotInfo(
                title="新能源赛道分化",
                source="新浪微博",
                category="新能源",
                score=85,
                timestamp=datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                url="https://weibo.com",
                related_stocks=["002594", "300750", "601012", "002460", "600406"],
                summary="新能源赛道内部出现明显分化迹象"
            ),
            HotspotInfo(
                title="消费复苏预期升温",
                source="新浪微博",
                category="消费",
                score=82,
                timestamp=datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                url="https://weibo.com",
                related_stocks=["600519", "000858", "000568", "000895", "600887"],
                summary="消费复苏预期持续升温，相关板块受关注"
            ),
            HotspotInfo(
                title="国企改革深化",
                source="新浪微博",
                category="改革",
                score=87,
                timestamp=datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                url="https://weibo.com",
                related_stocks=["601857", "601288", "601988", "601398", "601939"],
                summary="国企改革深化政策持续落地"
            )
        ]
    
    def _fetch_xueqiu_news(self) -> List[HotspotInfo]:
        """获取雪球网新闻热点"""
        logger.info("模拟获取雪球网新闻热点...")
        return [
            HotspotInfo(
                title="机构调仓换股",
                source="雪球",
                category="机构",
                score=90,
                timestamp=datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                url="https://xueqiu.com",
                related_stocks=["600519", "000001", "300750", "002594", "600036"],
                summary="公募基金等机构投资者开始调仓换股"
            ),
            HotspotInfo(
                title="北向资金流向",
                source="雪球",
                category="资金",
                score=88,
                timestamp=datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                url="https://xueqiu.com",
                related_stocks=["000002", "600031", "600887", "601688", "600519"],
                summary="北向资金流向成为市场风向标"
            ),
            HotspotInfo(
                title="科创板活跃",
                source="雪球",
                category="科创板",
                score=84,
                timestamp=datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                url="https://xueqiu.com",
                related_stocks=["688008", "688012", "688041", "688111", "688169"],
                summary="科创板交投活跃度有所提升"
            ),
            HotspotInfo(
                title="医药板块反弹",
                source="雪球",
                category="医药",
                score=81,
                timestamp=datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                url="https://xueqiu.com",
                related_stocks=["600276", "300142", "600519", "000999", "002007"],
                summary="医药板块出现反弹迹象"
            ),
            HotspotInfo(
                title="券商股异动",
                source="雪球",
                category="金融",
                score=79,
                timestamp=datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                url="https://xueqiu.com",
                related_stocks=["600030", "000776", "601211", "000166", "600958"],
                summary="券商股出现异动，市场预期有所改善"
            )
        ]
    
    def _fetch_jinshi_news(self) -> List[HotspotInfo]:
        """获取金十数据新闻热点"""
        logger.info("模拟获取金十数据新闻热点...")
        return [
            HotspotInfo(
                title="人民币汇率波动",
                source="金十数据",
                category="汇率",
                score=87,
                timestamp=datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                url="https://jinshi.com",
                related_stocks=["601988", "601398", "601939", "601288", "000001"],
                summary="人民币汇率双向波动加剧，影响出口企业"
            ),
            HotspotInfo(
                title="大宗商品价格",
                source="金十数据",
                category="商品",
                score=83,
                timestamp=datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                url="https://jinshi.com",
                related_stocks=["601899", "600547", "601600", "601898", "600395"],
                summary="大宗商品价格波动影响相关企业盈利"
            ),
            HotspotInfo(
                title="房地产政策松绑",
                source="金十数据",
                category="地产",
                score=85,
                timestamp=datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                url="https://jinshi.com",
                related_stocks=["000002", "000656", "000069", "600048", "600383"],
                summary="多地房地产政策边际松绑"
            ),
            HotspotInfo(
                title="基建投资加码",
                source="金十数据",
                category="基建",
                score=80,
                timestamp=datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                url="https://jinshi.com",
                related_stocks=["601668", "601669", "601186", "601789", "601117"],
                summary="基建投资力度有望进一步加大"
            ),
            HotspotInfo(
                title="电力供需平衡",
                source="金十数据",
                category="电力",
                score=77,
                timestamp=datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                url="https://jinshi.com",
                related_stocks=["600028", "600021", "600027", "600863", "600011"],
                summary="夏季电力供需平衡面临考验"
            )
        ]
    
    def _fetch_eastmoney_news(self) -> List[HotspotInfo]:
        """获取东方财富新闻热点"""
        logger.info("模拟获取东方财富新闻热点...")
        return [
            HotspotInfo(
                title="两融余额变化",
                source="东方财富",
                category="资金",
                score=86,
                timestamp=datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                url="https://eastmoney.com",
                related_stocks=["600570", "600837", "601377", "000728", "000750"],
                summary="融资融券余额变化反映市场情绪"
            ),
            HotspotInfo(
                title="新股发行节奏",
                source="东方财富",
                category="IPO",
                score=79,
                timestamp=datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                url="https://eastmoney.com",
                related_stocks=["688001", "688002", "301001", "301002", "001201"],
                summary="新股发行节奏影响市场流动性"
            ),
            HotspotInfo(
                title="行业轮动加速",
                source="东方财富",
                category="行业",
                score=84,
                timestamp=datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                url="https://eastmoney.com",
                related_stocks=["000988", "600031", "600030", "601377", "600958"],
                summary="行业轮动速度明显加快"
            ),
            HotspotInfo(
                title="外资配置动向",
                source="东方财富",
                category="外资",
                score=88,
                timestamp=datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                url="https://eastmoney.com",
                related_stocks=["000858", "600519", "000001", "600036", "601318"],
                summary="外资配置A股动向值得关注"
            ),
            HotspotInfo(
                title="政策利好频出",
                source="东方财富",
                category="政策",
                score=85,
                timestamp=datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                url="https://eastmoney.com",
                related_stocks=["601857", "601012", "600028", "601688", "601988"],
                summary="多项政策利好陆续出台"
            )
        ]
    
    def _fetch_cailian_news(self) -> List[HotspotInfo]:
        """获取财联社新闻热点"""
        logger.info("模拟获取财联社新闻热点...")
        return [
            HotspotInfo(
                title="宏观数据发布",
                source="财联社",
                category="宏观",
                score=92,
                timestamp=datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                url="https://cailianpress.com",
                related_stocks=["000001", "600036", "601318", "601398", "601988"],
                summary="最新宏观经济数据发布，影响市场预期"
            ),
            HotspotInfo(
                title="监管政策更新",
                source="财联社",
                category="监管",
                score=89,
                timestamp=datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                url="https://cailianpress.com",
                related_stocks=["600030", "000776", "601211", "000166", "600958"],
                summary="金融监管政策更新，影响行业发展"
            ),
            HotspotInfo(
                title="产业政策支持",
                source="财联社",
                category="产业",
                score=86,
                timestamp=datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                url="https://cailianpress.com",
                related_stocks=["002475", "300750", "600519", "002594", "601012"],
                summary="新兴产业政策支持力度加大"
            ),
            HotspotInfo(
                title="公司重大公告",
                source="财联社",
                category="公告",
                score=83,
                timestamp=datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                url="https://cailianpress.com",
                related_stocks=["000001", "600519", "300750", "002594", "600036"],
                summary="多家公司发布重大公告"
            ),
            HotspotInfo(
                title="会议政策导向",
                source="财联社",
                category="会议",
                score=87,
                timestamp=datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                url="https://cailianpress.com",
                related_stocks=["601857", "600028", "601688", "601988", "601398"],
                summary="重要会议透露政策导向"
            )
        ]
    
    def _fetch_wallstreetcn_news(self) -> List[HotspotInfo]:
        """获取华尔街见闻新闻热点"""
        logger.info("模拟获取华尔街见闻新闻热点...")
        return [
            HotspotInfo(
                title="美股影响A股",
                source="华尔街见闻",
                category="美股",
                score=90,
                timestamp=datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                url="https://wallstreetcn.com",
                related_stocks=["600519", "000001", "300750", "002594", "600036"],
                summary="美股走势对A股影响增强"
            ),
            HotspotInfo(
                title="汇率风险对冲",
                source="华尔街见闻",
                category="汇率",
                score=85,
                timestamp=datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                url="https://wallstreetcn.com",
                related_stocks=["601988", "601398", "601939", "601288", "000001"],
                summary="汇率风险管理需求上升"
            ),
            HotspotInfo(
                title="全球流动性变化",
                source="华尔街见闻",
                category="流动性",
                score=88,
                timestamp=datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                url="https://wallstreetcn.com",
                related_stocks=["600036", "601318", "000001", "601398", "601988"],
                summary="全球流动性环境变化影响资产价格"
            ),
            HotspotInfo(
                title="商品期货联动",
                source="华尔街见闻",
                category="商品",
                score=82,
                timestamp=datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                url="https://wallstreetcn.com",
                related_stocks=["601899", "600547", "601600", "601898", "600395"],
                summary="国内外商品期货联动性增强"
            ),
            HotspotInfo(
                title="避险情绪升温",
                source="华尔街见闻",
                category="避险",
                score=84,
                timestamp=datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                url="https://wallstreetcn.com",
                related_stocks=["600188", "600398", "600999", "000751", "000519"],
                summary="避险情绪升温，相关资产受青睐"
            )
        ]
    
    def _fetch_zhitongcaijing_news(self) -> List[HotspotInfo]:
        """获取智通财经新闻热点"""
        logger.info("模拟获取智通财经新闻热点...")
        return [
            HotspotInfo(
                title="港股通资金流向",
                source="智通财经",
                category="港股",
                score=87,
                timestamp=datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                url="https://zhitongcaijing.com",
                related_stocks=["00700", "03690", "09988", "09618", "01810"],
                summary="港股通资金流向影响港股表现"
            ),
            HotspotInfo(
                title="中概股回归潮",
                source="智通财经",
                category="中概股",
                score=84,
                timestamp=datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                url="https://zhitongcaijing.com",
                related_stocks=["09988", "09618", "09888", "02015", "09868"],
                summary="中概股回归A股或港股趋势明显"
            ),
            HotspotInfo(
                title="南向资金配置",
                source="智通财经",
                category="资金",
                score=86,
                timestamp=datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                url="https://zhitongcaijing.com",
                related_stocks=["00700", "09988", "09618", "03690", "01810"],
                summary="南向资金配置港股策略"
            ),
            HotspotInfo(
                title="互联互通扩容",
                source="智通财经",
                category="制度",
                score=81,
                timestamp=datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                url="https://zhitongcaijing.com",
                related_stocks=["00700", "03690", "09988", "09618", "01810"],
                summary="沪深港通标的扩容进展"
            ),
            HotspotInfo(
                title="政策协调效应",
                source="智通财经",
                category="政策",
                score=79,
                timestamp=datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                url="https://zhitongcaijing.com",
                related_stocks=["00700", "09988", "09618", "03690", "01810"],
                summary="境内外政策协调对市场的影响"
            )
        ]
    
    def _fetch_yicai_news(self) -> List[HotspotInfo]:
        """获取第一财经新闻热点"""
        logger.info("模拟获取第一财经新闻热点...")
        return [
            HotspotInfo(
                title="经济数据解读",
                source="第一财经",
                category="经济",
                score=91,
                timestamp=datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                url="https://yicai.com",
                related_stocks=["000001", "600036", "601318", "601398", "601988"],
                summary="最新经济数据解读及市场影响"
            ),
            HotspotInfo(
                title="产业转型升级",
                source="第一财经",
                category="产业",
                score=85,
                timestamp=datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                url="https://yicai.com",
                related_stocks=["002475", "300750", "600519", "002594", "601012"],
                summary="产业转型升级进程加速"
            ),
            HotspotInfo(
                title="区域发展布局",
                source="第一财经",
                category="区域",
                score=82,
                timestamp=datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                url="https://yicai.com",
                related_stocks=["600000", "600004", "600007", "600008", "600009"],
                summary="区域发展战略布局推进"
            ),
            HotspotInfo(
                title="绿色发展机会",
                source="第一财经",
                category="绿色",
                score=80,
                timestamp=datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                url="https://yicai.com",
                related_stocks=["600292", "600486", "600526", "600578", "600642"],
                summary="绿色发展带来新投资机会"
            ),
            HotspotInfo(
                title="科技创新驱动",
                source="第一财经",
                category="科技",
                score=88,
                timestamp=datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                url="https://yicai.com",
                related_stocks=["688008", "688012", "688041", "688111", "688169"],
                summary="科技创新驱动经济发展"
            )
        ]
    
    def _fetch_douyin_trends(self) -> List[HotspotInfo]:
        """获取抖音热点"""
        logger.info("模拟获取抖音热点...")
        return [
            HotspotInfo(
                title="消费概念兴起",
                source="抖音",
                category="消费",
                score=83,
                timestamp=datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                url="https://douyin.com",
                related_stocks=["600519", "000858", "000568", "000895", "600887"],
                summary="短视频平台推动消费概念兴起"
            ),
            HotspotInfo(
                title="网红经济效应",
                source="抖音",
                category="网红经济",
                score=79,
                timestamp=datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                url="https://douyin.com",
                related_stocks=["002602", "603230", "603825", "002291", "002445"],
                summary="网红经济效应持续显现"
            ),
            HotspotInfo(
                title="内容创业机会",
                source="抖音",
                category="内容",
                score=76,
                timestamp=datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                url="https://douyin.com",
                related_stocks=["300033", "300654", "603444", "002712", "300242"],
                summary="内容创业带来新投资机会"
            ),
            HotspotInfo(
                title="直播电商发展",
                source="抖音",
                category="电商",
                score=81,
                timestamp=datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                url="https://douyin.com",
                related_stocks=["002127", "600642", "600827", "000725", "600728"],
                summary="直播电商发展势头良好"
            ),
            HotspotInfo(
                title="品牌营销创新",
                source="抖音",
                category="营销",
                score=77,
                timestamp=datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                url="https://douyin.com",
                related_stocks=["600880", "002607", "600383", "002717", "600633"],
                summary="品牌营销方式不断创新"
            )
        ]
    
    def _fetch_wechat_trends(self) -> List[HotspotInfo]:
        """获取微信热点"""
        logger.info("模拟获取微信热点...")
        return [
            HotspotInfo(
                title="私域流量价值",
                source="微信",
                category="私域",
                score=80,
                timestamp=datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                url="https://wechat.com",
                related_stocks=["000001", "002415", "600031", "002230", "600570"],
                summary="私域流量商业价值逐步体现"
            ),
            HotspotInfo(
                title="小程序生态",
                source="微信",
                category="小程序",
                score=78,
                timestamp=datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                url="https://wechat.com",
                related_stocks=["000001", "002415", "600570", "600837", "601358"],
                summary="微信小程序生态持续完善"
            ),
            HotspotInfo(
                title="企业微信应用",
                source="微信",
                category="企业微信",
                score=75,
                timestamp=datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                url="https://wechat.com",
                related_stocks=["000001", "002415", "600570", "600837", "000034"],
                summary="企业微信应用场景不断拓展"
            ),
            HotspotInfo(
                title="支付场景扩展",
                source="微信",
                category="支付",
                score=76,
                timestamp=datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                url="https://wechat.com",
                related_stocks=["000568", "600036", "000001", "601988", "601328"],
                summary="移动支付场景持续扩展"
            ),
            HotspotInfo(
                title="金融科技融合",
                source="微信",
                category="金融科技",
                score=82,
                timestamp=datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                url="https://wechat.com",
                related_stocks=["600570", "600837", "601377", "000577", "000039"],
                summary="金融科技与社交平台深度融合"
            )
        ]
    
    def _fetch_toutiao_trends(self) -> List[HotspotInfo]:
        """获取今日头条热点"""
        logger.info("模拟获取今日头条热点...")
        return [
            HotspotInfo(
                title="算法推荐影响",
                source="今日头条",
                category="算法",
                score=77,
                timestamp=datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                url="https://toutiao.com",
                related_stocks=["300033", "603444", "002291", "300242", "603533"],
                summary="算法推荐对信息传播影响显著"
            ),
            HotspotInfo(
                title="媒体融合发展",
                source="今日头条",
                category="媒体",
                score=74,
                timestamp=datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                url="https://toutiao.com",
                related_stocks=["600633", "600825", "601801", "601999", "000673"],
                summary="传统媒体与新媒体融合发展"
            ),
            HotspotInfo(
                title="内容分发网络",
                source="今日头条",
                category="技术",
                score=72,
                timestamp=datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                url="https://toutiao.com",
                related_stocks=["600850", "603000", "603421", "300628", "300010"],
                summary="内容分发网络技术持续演进"
            ),
            HotspotInfo(
                title="信息茧房效应",
                source="今日头条",
                category="社会",
                score=70,
                timestamp=datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                url="https://toutiao.com",
                related_stocks=["300033", "603444", "002291", "300242", "002602"],
                summary="信息茧房效应对社会影响讨论"
            ),
            HotspotInfo(
                title="广告精准投放",
                source="今日头条",
                category="广告",
                score=75,
                timestamp=datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                url="https://toutiao.com",
                related_stocks=["600880", "002607", "600633", "002717", "600383"],
                summary="广告精准投放技术提升效果"
            )
        ]


class MarketAnalyzer:
    """
    市场分析器
    
    职责：
    1. 获取当前A股和美股行情
    2. 分析基本面、财务比率等
    3. 结合热点信息进行综合分析
    """
    
    def __init__(self):
        self.data_manager = DataFetcherManager()
        self.ai_analyzer = get_analyzer()
    
    def get_current_market_condition(self) -> MarketCondition:
        """获取当前市场状况"""
        logger.info("获取当前市场状况...")
        
        # 获取主要指数
        indices = self.data_manager.get_main_indices()
        index_dict = {}
        for idx in indices:
            index_dict[idx.get('name', idx.get('code', 'Unknown'))] = {
                'current': idx.get('current'),
                'change_pct': idx.get('change_pct'),
                'volume': idx.get('volume'),
                'amount': idx.get('amount')
            }
        
        # 获取市场涨跌统计
        stats = self.data_manager.get_market_stats()
        
        # 获取板块排名
        up_sectors, down_sectors = self.data_manager.get_sector_rankings(5)
        
        # 分析市场情绪
        sentiment = self._analyze_market_sentiment(index_dict, stats, up_sectors)
        
        return MarketCondition(
            a_share_overall=self._summarize_a_share_condition(index_dict, stats),
            us_stock_overall=self._summarize_us_stock_condition(),
            sector_performance=self._get_sector_performance(up_sectors, down_sectors),
            market_sentiment=sentiment,
            major_indices=index_dict
        )
    
    def _summarize_a_share_condition(self, indices: Dict, stats: Dict) -> str:
        """总结A股整体情况"""
        summary_parts = []
        
        # 沪深300、上证指数等主要指数表现
        for name, data in indices.items():
            if any(keyword in name for keyword in ['上证', '沪深', '中证', '创业板']):
                change_pct = data.get('change_pct', 0)
                if change_pct is not None:
                    direction = "上涨" if change_pct > 0 else "下跌" if change_pct < 0 else "平盘"
                    summary_parts.append(f"{name}{direction}{abs(change_pct):.2f}%")
        
        # 市场涨跌统计
        up_count = stats.get('up_count', 0)
        down_count = stats.get('down_count', 0)
        total = up_count + down_count
        if total > 0:
            up_ratio = up_count / total * 100
            summary_parts.append(f"A股涨跌比{up_count}:{down_count}，上涨占比{up_ratio:.1f}%")
        
        return "，".join(summary_parts) if summary_parts else "A股整体表现平稳"
    
    def _summarize_us_stock_condition(self) -> str:
        """总结美股整体情况（模拟）"""
        return "美股三大指数涨跌互现，纳指小幅上涨，道指微跌，标普500平盘"
    
    def _get_sector_performance(self, up_sectors: List, down_sectors: List) -> Dict[str, float]:
        """获取板块表现"""
        performance = {}
        
        # 领涨板块
        for sector in up_sectors[:3]:
            name = sector.get('name', '未知板块')
            change_pct = sector.get('change_pct', 0)
            performance[f"领涨-{name}"] = change_pct
        
        # 领跌板块
        for sector in down_sectors[:3]:
            name = sector.get('name', '未知板块')
            change_pct = sector.get('change_pct', 0)
            performance[f"领跌-{name}"] = change_pct
        
        return performance
    
    def _analyze_market_sentiment(self, indices: Dict, stats: Dict, up_sectors: List) -> str:
        """分析市场情绪"""
        up_count = stats.get('up_count', 0)
        down_count = stats.get('down_count', 0)
        total = up_count + down_count
        
        if total == 0:
            return "市场情绪中性"
        
        up_ratio = up_count / total
        
        # 检查主要指数表现
        major_positive = 0
        major_total = 0
        for name, data in indices.items():
            if any(keyword in name for keyword in ['上证', '沪深', '创业板']):
                major_total += 1
                if data.get('change_pct', 0) > 0:
                    major_positive += 1
        
        major_sentiment = "积极" if major_positive/major_total > 0.6 else "消极" if major_positive/major_total < 0.4 else "中性"
        
        if up_ratio > 0.6:
            return f"市场情绪偏乐观，{major_sentiment}情绪为主导"
        elif up_ratio < 0.4:
            return f"市场情绪偏悲观，{major_sentiment}情绪为主导"
        else:
            return f"市场情绪相对均衡，{major_sentiment}情绪交织"
    
    def analyze_hotspot_impact(self, hotspot: HotspotInfo, market_condition: MarketCondition) -> List[OperationIdea]:
        """分析热点对市场的潜在影响并提出操作思路"""
        ideas = []
        
        # 对每个相关股票进行分析
        for stock_code in hotspot.related_stocks[:5]:  # 限制分析前5只股票
            try:
                # 获取股票基础信息
                stock_name = self.data_manager.get_stock_name(stock_code)
                
                # 获取技术面数据
                df, source = self.data_manager.get_daily_data(stock_code, days=30)
                
                if df is not None and not df.empty:
                    latest_data = df.iloc[-1] if len(df) > 0 else df
                    
                    # 构建分析上下文
                    context = {
                        'code': stock_code,
                        'stock_name': stock_name,
                        'date': datetime.now().strftime('%Y-%m-%d'),
                        'today': {
                            'close': latest_data.get('close', 0),
                            'pct_chg': latest_data.get('pct_chg', 0),
                            'volume': latest_data.get('volume', 0),
                            'ma5': latest_data.get('ma5', 0),
                            'ma10': latest_data.get('ma10', 0),
                            'ma20': latest_data.get('ma20', 0),
                        },
                        'hotspot': {
                            'title': hotspot.title,
                            'category': hotspot.category,
                            'score': hotspot.score,
                            'summary': hotspot.summary
                        },
                        'market_condition': {
                            'a_share_overall': market_condition.a_share_overall,
                            'us_stock_overall': market_condition.us_stock_overall,
                            'market_sentiment': market_condition.market_sentiment
                        }
                    }
                    
                    # 使用AI分析热点对该股票的影响
                    ai_result = self.ai_analyzer.analyze(context)
                    
                    if ai_result.success:
                        # 根据AI分析结果生成操作思路
                        idea = OperationIdea(
                            target_stocks=[stock_code],
                            operation_type=ai_result.operation_advice,
                            reason=f"受'{hotspot.title}'热点影响，{ai_result.analysis_summary}",
                            timing="明日关注",
                            risk_level=ai_result.confidence_level,
                            price_target={
                                'target': latest_data.get('close', 0) * (1 + ai_result.sentiment_score/1000),
                                'stop_loss': latest_data.get('close', 0) * 0.95
                            } if ai_result.sentiment_score > 60 else None
                        )
                        ideas.append(idea)
                    else:
                        # AI分析失败时的备选方案
                        idea = OperationIdea(
                            target_stocks=[stock_code],
                            operation_type="观望",
                            reason=f"热点'{hotspot.title}'可能影响该股，待进一步确认",
                            timing="明日观察",
                            risk_level="中",
                            price_target=None
                        )
                        ideas.append(idea)
            except Exception as e:
                logger.error(f"分析股票 {stock_code} 时出错: {e}")
                continue
        
        return ideas


class HotspotAnalysisEngine:
    """
    热点分析引擎
    
    职责：
    1. 整合热点跟踪和市场分析
    2. 生成A股操作思路
    3. 提供完整的分析报告
    """
    
    def __init__(self):
        self.hotspot_tracker = GlobalHotspotTracker()
        self.market_analyzer = MarketAnalyzer()
        self.ai_adapter = AIAdapter()
    
    def generate_hotspot_analysis_report(self) -> Dict[str, Any]:
        """生成热点分析报告"""
        logger.info("开始生成热点分析报告...")
        
        # 1. 获取全球热点信息
        global_hotspots = self.hotspot_tracker.fetch_global_hotspots()
        
        # 2. 获取市场状况
        market_condition = self.market_analyzer.get_current_market_condition()
        
        # 3. 分析热点影响并生成操作思路
        all_operation_ideas = []
        analyzed_hotspots = []
        
        for source, hotspots in global_hotspots.items():
            for hotspot in hotspots:
                # 分析该热点对市场的潜在影响
                ideas = self.market_analyzer.analyze_hotspot_impact(hotspot, market_condition)
                all_operation_ideas.extend(ideas)
                
                analyzed_hotspots.append({
                    'title': hotspot.title,
                    'source': hotspot.source,
                    'category': hotspot.category,
                    'score': hotspot.score,
                    'timestamp': hotspot.timestamp,
                    'url': hotspot.url,
                    'summary': hotspot.summary,
                    'related_stocks': hotspot.related_stocks[:3],  # 只显示前3只相关股票
                    'analysis_ideas': [self._format_operation_idea(idea) for idea in ideas[:2]]  # 只显示前2个操作思路
                })
        
        # 4. 按热度分数排序热点
        analyzed_hotspots.sort(key=lambda x: x['score'], reverse=True)
        
        # 5. 按操作建议优先级排序操作思路
        all_operation_ideas.sort(key=lambda x: self._get_operation_priority(x.operation_type), reverse=True)
        
        # 6. 生成AI综合分析
        ai_synthesis = self._generate_ai_synthesis(analyzed_hotspots, market_condition, all_operation_ideas)
        
        # 7. 生成明日A股操作思路
        a_share_ideas = self._generate_a_share_operation_ideas(all_operation_ideas)
        
        report = {
            'report_time': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
            'market_condition': {
                'a_share_overall': market_condition.a_share_overall,
                'us_stock_overall': market_condition.us_stock_overall,
                'market_sentiment': market_condition.market_sentiment,
                'major_indices': market_condition.major_indices,
                'sector_performance': market_condition.sector_performance
            },
            'global_hotspots': analyzed_hotspots,
            'operation_ideas': [self._format_operation_idea(idea) for idea in all_operation_ideas[:10]],  # 限制显示前10个
            'a_share_operation_ideas': a_share_ideas,
            'ai_synthesis': ai_synthesis,
            'data_sources': list(global_hotspots.keys())
        }
        
        logger.info("热点分析报告生成完成")
        return report
    
    def _get_operation_priority(self, operation_type: str) -> int:
        """获取操作类型的优先级"""
        priority_map = {
            '买入': 5,
            '加仓': 4,
            '持有': 3,
            '观望': 2,
            '减仓': 1,
            '卖出': 0
        }
        return priority_map.get(operation_type, 2)
    
    def _format_operation_idea(self, idea: OperationIdea) -> Dict[str, Any]:
        """格式化操作思路"""
        return {
            'target_stocks': idea.target_stocks,
            'operation_type': idea.operation_type,
            'reason': idea.reason,
            'timing': idea.timing,
            'risk_level': idea.risk_level,
            'price_target': idea.price_target
        }
    
    def _generate_ai_synthesis(self, hotspots: List[Dict], market_condition: MarketCondition, ideas: List[OperationIdea]) -> str:
        """生成AI综合分析"""
        try:
            prompt = f"""
            基于以下信息，生成一份综合分析报告：

            市场状况：
            - A股整体：{market_condition.a_share_overall}
            - 美股整体：{market_condition.us_stock_overall}
            - 市场情绪：{market_condition.market_sentiment}

            主要热点：
            {chr(10).join([f"- {h['title']} ({h['source']}, 热度:{h['score']})" for h in hotspots[:5]])}

            操作思路：
            {chr(10).join([f"- {idea.operation_type} {','.join(idea.target_stocks[:2])} 理由:{idea.reason[:50]}..." for idea in ideas[:5]])}

            请从基本面、财务比率、商业模式、管理实力、竞争优势和长期潜力角度，
            综合分析当前市场状况和热点影响，给出专业的投资建议。
            """
            
            response = self.ai_adapter.call_llm(prompt)
            return response if response else "AI综合分析暂时不可用"
        except Exception as e:
            logger.error(f"生成AI综合分析时出错: {e}")
            return "AI综合分析生成失败"
    
    def _generate_a_share_operation_ideas(self, all_ideas: List[OperationIdea]) -> List[Dict[str, Any]]:
        """生成A股操作思路"""
        # 筛选出A股相关的操作思路
        a_share_ideas = []
        for idea in all_ideas:
            # 检查是否包含A股代码（6位数字）
            a_share_codes = [code for code in idea.target_stocks if re.match(r'^\d{6}$', code)]
            if a_share_codes:
                a_share_ideas.append({
                    'stocks': a_share_codes,
                    'operation': idea.operation_type,
                    'reason': idea.reason,
                    'timing': idea.timing,
                    'risk_level': idea.risk_level,
                    'priority': self._get_operation_priority(idea.operation_type)
                })
        
        # 按优先级排序
        a_share_ideas.sort(key=lambda x: x['priority'], reverse=True)
        
        # 提取明日重点关注的A股操作思路
        tomorrow_focus = []
        for idea in a_share_ideas[:5]:  # 只返回前5个最重要的
            tomorrow_focus.append({
                'target_stocks': idea['stocks'],
                'operation_type': idea['operation'],
                'reason': idea['reason'],
                'timing': '明日重点关注',
                'risk_assessment': self._assess_risk(idea['risk_level'], idea['operation']),
                'execution_tips': self._get_execution_tips(idea['operation'])
            })
        
        return tomorrow_focus
    
    def _assess_risk(self, risk_level: str, operation_type: str) -> str:
        """评估风险"""
        base_risk = risk_level
        if operation_type in ['买入', '加仓']:
            risk_multiplier = " + 高杠杆风险" if risk_level == "高" else " + 适度风险"
        elif operation_type in ['减仓', '卖出']:
            risk_multiplier = " + 错失机会风险" if risk_level == "低" else ""
        else:
            risk_multiplier = ""
        
        return f"{base_risk}{risk_multiplier}"
    
    def _get_execution_tips(self, operation_type: str) -> str:
        """获取执行建议"""
        tips = {
            '买入': '建议分批建仓，控制仓位，设置止损位',
            '加仓': '确认趋势延续性后再加仓，注意资金管理',
            '持有': '密切关注市场变化，设定止盈止损位',
            '观望': '等待明确信号再行动，保持现金储备',
            '减仓': '分批减仓，锁定部分利润',
            '卖出': '果断执行，避免犹豫造成损失'
        }
        return tips.get(operation_type, '谨慎操作，做好风险管理')