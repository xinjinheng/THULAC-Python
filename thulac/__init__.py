#__coding:utf-8
from .character.CBModel import CBModel
from .character.CBNGramFeature import CBNGramFeature
from .character.CBTaggingDecoder import CBTaggingDecoder
from .manage.Preprocesser import Preprocesser
from .manage.Postprocesser import Postprocesser
from .manage.Filter import Filter
from .manage.TimeWord import TimeWord
from .manage.Punctuation import Punctuation
from .manage.SoExtention import *
from .manage.logger import logger
from .manage.monitor import monitor
from .base.compatibility import decodeGenerator, cInputGenerator, encodeGenerator
from .correction.Correction import Correction
from functools import reduce, partial
import itertools
import time
import os
import re
import sys
import traceback

decode = decodeGenerator()
cInput = cInputGenerator()
encode = encodeGenerator()

'''程序入口，提供所有面向用户的接口'''
class thulac:
    def __init__(self, user_dict = None, model_path = None, T2S = False, \
                 seg_only = False, filt = False, max_length = 50000, deli='_', rm_space=False):
        '''初始化函数，传入用户设置的参数，并且根据参数初始化不同
        模型（调入不同的.dat文件，该文件存储了一个双数组trie树）'''
        self.__user_specified_dict_name = user_dict
        self.__model_path_char = model_path
        self.__separator = deli
        self.__useT2S = T2S
        self.__seg_only = seg_only
        self.__use_filter = filt
        self.__maxLength = max_length
        self.rmSpace = rm_space
        self.__coding = "utf-8"
        self.__prefix = self.__setPrefix()
        self.__poc_cands = []
        self.__cws_tagging_decoder = None
        self.__tagging_decoder = None
        self.__preprocesserpreprocesser = Preprocesser(rm_space=rm_space)
        self.__nsDict = None
        self.__idiomDict = None
        self.__userDict = None
        self.__timeword = TimeWord()
        self.__punctuation = None
        self.__correction = None
        self.__myfilter = None
        self.__so = None

        try:
            # 加载繁简转换模型
            self.__preprocesserpreprocesser.setT2SMap((self.__prefix+"t2s.dat"))
            logger.info("繁简转换模型加载成功")
        except Exception as e:
            logger.error(f"繁简转换模型加载失败: {str(e)}")
            raise

        try:
            # 加载地名词典
            self.__nsDict = Postprocesser((self.__prefix+"ns.dat"), "ns", False)
            logger.info("地名词典加载成功")
        except Exception as e:
            logger.error(f"地名词典加载失败: {str(e)}")
            raise

        try:
            # 加载成语词典
            self.__idiomDict = Postprocesser((self.__prefix+"idiom.dat"), "i", False)
            logger.info("成语词典加载成功")
        except Exception as e:
            logger.error(f"成语词典加载失败: {str(e)}")
            raise

        try:
            # 加载标点符号处理模块
            self.__punctuation = Punctuation(self.__prefix+"singlepun.dat")
            logger.info("标点符号处理模块加载成功")
        except Exception as e:
            logger.error(f"标点符号处理模块加载失败: {str(e)}")
            raise

        # 加载用户自定义词典
        if(self.__user_specified_dict_name):
            try:
                self.__userDict = Postprocesser(self.__user_specified_dict_name, "uw", True)
                logger.info(f"用户自定义词典 {self.__user_specified_dict_name} 加载成功")
            except Exception as e:
                logger.error(f"用户自定义词典 {self.__user_specified_dict_name} 加载失败: {str(e)}")
                raise

        # 加载过滤模块
        if(self.__use_filter):
            try:
                self.__myfilter = Filter((self.__prefix+"xu.dat"), (self.__prefix+"time.dat"))
                logger.info("过滤模块加载成功")
            except Exception as e:
                logger.error(f"过滤模块加载失败: {str(e)}")
                raise

        # 加载分词模型
        try:
            if(self.__seg_only):
                self.__cws_tagging_decoder = CBTaggingDecoder()
                self.__cws_tagging_decoder.init((self.__prefix+"cws_model.bin"), (self.__prefix+"cws_dat.bin"),(self.__prefix+"cws_label.txt"))
                self.__cws_tagging_decoder.threshold = 0
                self.__cws_tagging_decoder.separator = self.__separator
                self.__cws_tagging_decoder.setLabelTrans()
                logger.info("分词模型加载成功")
            else:
                self.__tagging_decoder = CBTaggingDecoder()
                self.__tagging_decoder.init((self.__prefix+"model_c_model.bin"),(self.__prefix+"model_c_dat.bin"),(self.__prefix+"model_c_label.txt"))
                self.__tagging_decoder.threshold = 10000
                self.__tagging_decoder.separator = self.__separator
                self.__tagging_decoder.setLabelTrans()
                logger.info("分词和词性标注模型加载成功")
        except Exception as e:
            logger.error(f"模型加载失败: {str(e)}")
            raise

        # 加载纠错模块
        try:
            self.__correction = Correction()
            logger.info("纠错模块加载成功")
        except Exception as e:
            logger.warning(f"纠错模块加载失败: {str(e)}")
            logger.warning("将继续使用其他功能，但纠错功能将不可用")

    def __setPrefix(self):
        '''获取程序运行的路径，以此来确定models的绝对路径以及其他资源文件的路径'''
        __prefix = ""
        if(self.__model_path_char is not None):
            __prefix = self.__model_path_char
            if(__prefix[-1] != "/"):
                __prefix = __prefix + "/"
            
            # 验证模型路径是否存在
            if not os.path.exists(__prefix):
                error_msg = f"模型路径 {__prefix} 不存在"
                logger.error(error_msg)
                raise FileNotFoundError(error_msg)
        else:
            __prefix = os.path.dirname(os.path.realpath(__file__))+"/models/"
            
            # 验证默认模型路径是否存在
            if not os.path.exists(__prefix):
                error_msg = f"默认模型路径 {__prefix} 不存在"
                logger.error(error_msg)
                raise FileNotFoundError(error_msg)
        return __prefix

    def __cutWithOutMethod(self, oiraw, cut_method, text = True):
        '''分词，先将原始句子split为一个数组，之后遍历每一行，调用对单行分词的函数（有两种）。
        text=True会返回分词好的字符串，为False则会返回一个二位数组方便用户做后续处理。
        函数中有一些细节处理主要是用于规范输出格式'''
        oiraw = oiraw.split('\n')
        txt = ""
        array = []
        if(text):
            for line in oiraw:
                if(self.__seg_only):
                    temp_txt = reduce(lambda x, y: x + ' ' + y if y != " " else x, cut_method(line), '') + '\n'
                else:
                    temp_txt = reduce(lambda x, y: x + ' ' + "".join(y), cut_method(line), '') + '\n'
                txt += temp_txt[1:]
            return txt[:-1]
        else:
            for line in oiraw:
                if(line):
                    if(self.__seg_only):
                        array += (reduce(lambda x, y: x + [[y, '']], cut_method(line), []))
                    else:
                        array += (reduce(lambda x, y: x + [[y[0], y[2]]], cut_method(line), []))
                array += [['\n', '']]
            return array[:-1]



    def cut(self, oiraw, text = False):
        try:
            result = self.__cutWithOutMethod(oiraw, self.__cutline, text = text)
            return result
        except Exception as e:
            logger.error(f"分词过程中发生错误: {str(e)}")
            logger.error(traceback.format_exc())
            raise

    def fast_cut(self, oiraw, text = False):
        try:
            result = self.__cutWithOutMethod(oiraw, self.__fast_cutline, text = text)
            return result
        except Exception as e:
            logger.error(f"快速分词过程中发生错误: {str(e)}")
            logger.error(traceback.format_exc())
            raise

    def correct(self, oiraw):
        """
        纠错文本
        :param oiraw: 待纠错文本
        :return: 纠错后的文本
        """
        try:
            if not self.__correction:
                raise RuntimeError("纠错模块未加载，请检查模型文件是否存在")
            
            result = self.__correction.correct(oiraw)
            return result
        except Exception as e:
            logger.error(f"纠错过程中发生错误: {str(e)}")
            logger.error(traceback.format_exc())
            raise

    def correct_batch(self, oiraws):
        """
        批量纠错文本
        :param oiraws: 待纠错文本列表
        :return: 纠错后的文本列表
        """
        try:
            if not self.__correction:
                raise RuntimeError("纠错模块未加载，请检查模型文件是否存在")
            
            result = self.__correction.correct_batch(oiraws)
            return result
        except Exception as e:
            logger.error(f"批量纠错过程中发生错误: {str(e)}")
            logger.error(traceback.format_exc())
            raise

    def __cutline(self, oiraw):
        '''对单行进行分词，这段函数包含前处理preprogress.py以及一系列后处理，将分词结果返回为一个map'''
        try:
            if not oiraw:
                logger.debug("输入文本为空，跳过分词")
                return []
            oiraw = decode(oiraw)
            vec = []
            if(len(oiraw) < self.__maxLength):
                vec.append(oiraw)
            else:
                vec = self.__cutRaw(oiraw, self.__maxLength)
            ans = []
            total_length = len(oiraw)
            
            for oiraw in vec:
                if(self.__useT2S):
                    traw, __poc_cands = self.__preprocesserpreprocesser.clean(oiraw)
                    raw = self.__preprocesserpreprocesser.T2S(traw)
                else:
                    raw, __poc_cands = self.__preprocesserpreprocesser.clean(oiraw)
                    # raw = oiraw

                if(len(raw) > 0):
                    if(self.__seg_only):
                        tmp, tagged = self.__cws_tagging_decoder.segmentTag(raw, __poc_cands)
                        segged = self.__cws_tagging_decoder.get_seg_result()
                        if(self.__userDict is not None):
                            self.__userDict.adjustSeg(segged)
                        if(self.__use_filter):
                            self.__myfilter.adjustSeg(segged)
                        self.__nsDict.adjustSeg(segged)
                        self.__idiomDict.adjustSeg(segged)
                        self.__timeword.adjustSeg(segged)
                        self.__punctuation.adjustSeg(segged)
                        ans.extend(segged)
                        # return list(map(lambda x: encode(x), segged))
                        
                    else:
                        tmp, tagged = self.__tagging_decoder.segmentTag(raw, __poc_cands)
                        if(self.__userDict is not None):
                            self.__userDict.adjustTag(tagged)
                        if(self.__use_filter):
                            self.__myfilter.adjustTag(tagged)
                        self.__nsDict.adjustTag(tagged)
                        self.__idiomDict.adjustTag(tagged)
                        self.__timeword.adjustTag(tagged)
                        self.__punctuation.adjustTag(tagged)
                        ans.extend(tagged)
            
            # 记录分词性能
            monitor.record_performance(total_length)
            
            if(self.__seg_only):
                return map(lambda x: encode(x), ans)
            else:
                return map(lambda x: (encode(x[0]), encode(x[1]), encode(x[2])), ans)
        except Exception as e:
            logger.error(f"分词过程中发生错误: {str(e)}")
            logger.error(traceback.format_exc())
            raise
        
    def foo(self, x):
        return x
    def __SoInit(self):
        '''fast_cut函数需要使用thulac.so，在这里导入.so文件'''
        try:
            if(not self.__user_specified_dict_name):
                self.__user_specified_dict_name = ''
            return SoExtention(self.__prefix, self.__user_specified_dict_name, self.__useT2S, self.__seg_only)
        except Exception as e:
            error_msg = f"加载thulac.so失败: {str(e)}"
            logger.error(error_msg)
            logger.error(traceback.format_exc())
            raise ImportError(error_msg)

    def __fast_cutline(self, oiraw):
        try:
            if not oiraw:
                logger.debug("输入文本为空，跳过快速分词")
                return []
            if(not self.__so):
                self.__so = self.__SoInit()
            result = self.__so.seg(oiraw).split()
            if not self.__seg_only:
                result = map(lambda x: re.split(r'(_)', x), result)
            
            # 记录分词性能
            monitor.record_performance(len(oiraw))
            
            return result
        except Exception as e:
            logger.error(f"快速分词过程中发生错误: {str(e)}")
            logger.error(traceback.format_exc())
            raise


    def run(self):
        '''命令行交互程序'''
        try:
            while(True):
                oiraw = cInput()
                if(len(oiraw) < 1):
                    break
                cutted = self.cut(oiraw, text = True)
                print(cutted)
        except KeyboardInterrupt:
            logger.info("用户中断程序执行")
            print("\n程序已被中断")
        except Exception as e:
            logger.error(f"命令行交互过程中发生错误: {str(e)}")
            logger.error(traceback.format_exc())
            print(f"错误: {str(e)}")
            
    def cut_f(self, input_file, output_file):
        try:
            # 验证输入文件是否存在
            if not os.path.exists(input_file):
                error_msg = f"输入文件 {input_file} 不存在"
                logger.error(error_msg)
                raise FileNotFoundError(error_msg)
            
            # 验证输出文件路径是否可写
            output_dir = os.path.dirname(output_file)
            if output_dir and not os.path.exists(output_dir):
                os.makedirs(output_dir)
                logger.info(f"创建输出目录 {output_dir}")
            
            # 获取文件大小
            file_size = os.path.getsize(input_file)
            monitor.set_file_size(file_size)
            logger.info(f"开始处理文件 {input_file}")
            
            # 打开文件
            input_f = open(input_file, 'r', encoding='utf-8')
            output_f = open(output_file, 'w', encoding='utf-8')
            
            # 记录开始时间
            monitor.start()
            processed_bytes = 0
            
            # 逐行处理
            for line in input_f:
                cutted = self.cut(line, text = True)
                output_f.write(cutted + "\n")
                
                # 更新进度
                processed_bytes += len(line.encode('utf-8'))
                monitor.update_progress(processed_bytes)
            
            # 关闭文件
            output_f.close()
            input_f.close()
            
            # 记录结束时间
            monitor.stop()
            
            # 打印处理结果
            stats = monitor.get_processed_stats()
            logger.info(f"文件 {input_file} 处理完成，共处理 {stats['processed_chars']} 字符，耗时 {stats['elapsed_time']:.2f} 秒，平均 {stats['processed_chars']/stats['elapsed_time']:.2f} 字符/秒")
            print(f"successfully cut file {input_file}!")
            print(f"处理统计: {stats['processed_chars']} 字符, {stats['elapsed_time']:.2f} 秒, {stats['processed_chars']/stats['elapsed_time']:.2f} 字符/秒")
            
        except KeyboardInterrupt:
            logger.info("用户中断文件处理")
            print("\n文件处理已被中断")
        except PermissionError:
            error_msg = f"没有权限访问文件 {input_file} 或 {output_file}"
            logger.error(error_msg)
            print(f"错误: {error_msg}")
        except Exception as e:
            logger.error(f"文件处理过程中发生错误: {str(e)}")
            logger.error(traceback.format_exc())
            print(f"错误: {str(e)}")

    def fast_cut_f(self, input_file, output_file):
        try:
            # 验证输入文件是否存在
            if not os.path.exists(input_file):
                error_msg = f"输入文件 {input_file} 不存在"
                logger.error(error_msg)
                raise FileNotFoundError(error_msg)
            
            # 验证输出文件路径是否可写
            output_dir = os.path.dirname(output_file)
            if output_dir and not os.path.exists(output_dir):
                os.makedirs(output_dir)
                logger.info(f"创建输出目录 {output_dir}")
            
            # 获取文件大小
            file_size = os.path.getsize(input_file)
            monitor.set_file_size(file_size)
            logger.info(f"开始快速处理文件 {input_file}")
            
            # 打开文件
            input_f = open(input_file, 'r', encoding='utf-8')
            output_f = open(output_file, 'w', encoding='utf-8')
            
            # 记录开始时间
            monitor.start()
            processed_bytes = 0
            
            # 逐行处理
            for line in input_f:
                cutted = self.fast_cut(line, text = True)
                output_f.write(cutted + "\n")
                
                # 更新进度
                processed_bytes += len(line.encode('utf-8'))
                monitor.update_progress(processed_bytes)
            
            # 关闭文件
            output_f.close()
            input_f.close()
            
            # 记录结束时间
            monitor.stop()
            
            # 打印处理结果
            stats = monitor.get_processed_stats()
            logger.info(f"文件 {input_file} 快速处理完成，共处理 {stats['processed_chars']} 字符，耗时 {stats['elapsed_time']:.2f} 秒，平均 {stats['processed_chars']/stats['elapsed_time']:.2f} 字符/秒")
            print(f"successfully fast cut file {input_file}!")
            print(f"处理统计: {stats['processed_chars']} 字符, {stats['elapsed_time']:.2f} 秒, {stats['processed_chars']/stats['elapsed_time']:.2f} 字符/秒")
            
        except KeyboardInterrupt:
            logger.info("用户中断快速文件处理")
            print("\n快速文件处理已被中断")
        except PermissionError:
            error_msg = f"没有权限访问文件 {input_file} 或 {output_file}"
            logger.error(error_msg)
            print(f"错误: {error_msg}")
        except Exception as e:
            logger.error(f"快速文件处理过程中发生错误: {str(e)}")
            logger.error(traceback.format_exc())
            print(f"错误: {str(e)}")

    def __cutRaw(self, oiraw, maxLength):
        '''现将句子按句子完结符号切分，如果切分完后一个句子长度超过限定值
        ，再对该句子进行切分'''
        vec = []
        m = re.findall(u".*?[。？！；;!?]", oiraw)
        num, l, last = 0, 0, 0
        for i in range(len(m)):
            if(num + len(m[i]) >= maxLength):
                vec.append("".join(m[last:i]))
                last = i
                num = len(m[i])
            else:
                num += len(m[i])
            l += len(m[i])
        if(len(oiraw)-l + num >= maxLength):
            vec.append("".join(m[last:len(m)]))
            vec.append(oiraw[l:])
        else:
            vec.append(oiraw[l-num:])
        return vec

    def multiprocessing_cut_f(self, input_file, output_file, core = 0):
        try:
            # 验证输入文件是否存在
            if not os.path.exists(input_file):
                error_msg = f"输入文件 {input_file} 不存在"
                logger.error(error_msg)
                raise FileNotFoundError(error_msg)
            
            # 验证输出文件路径是否可写
            output_dir = os.path.dirname(output_file)
            if output_dir and not os.path.exists(output_dir):
                os.makedirs(output_dir)
                logger.info(f"创建输出目录 {output_dir}")
            
            # 获取文件大小
            file_size = os.path.getsize(input_file)
            monitor.set_file_size(file_size)
            logger.info(f"开始多进程处理文件 {input_file}")
            
            # 打开文件
            input_f = open(input_file, 'r', encoding='utf-8')
            f = input_f.readlines()
            input_f.close()
            
            # 记录开始时间
            monitor.start()
            
            # 创建进程池
            from multiprocessing import Pool
            if core:
                p = Pool(1)
            else:
                p = Pool()
            
            # 并行处理
            cutline = partial(_cutline, self)
            x = p.map(func_cutline, itertools.izip(itertools.repeat(self), f))
            p.close()
            p.join()
            
            # 写入结果
            output_f = open(output_file, 'w', encoding='utf-8')
            for line in x:
                line_text = " ".join(line)
                output_f.write(line_text)
            output_f.close()
            
            # 记录结束时间
            monitor.stop()
            
            # 打印处理结果
            stats = monitor.get_processed_stats()
            logger.info(f"文件 {input_file} 多进程处理完成，共处理 {stats['processed_chars']} 字符，耗时 {stats['elapsed_time']:.2f} 秒，平均 {stats['processed_chars']/stats['elapsed_time']:.2f} 字符/秒")
            print(f"successfully multiprocessing cut file {input_file}!")
            print(f"处理统计: {stats['processed_chars']} 字符, {stats['elapsed_time']:.2f} 秒, {stats['processed_chars']/stats['elapsed_time']:.2f} 字符/秒")
            
        except KeyboardInterrupt:
            logger.info("用户中断多进程文件处理")
            print("\n多进程文件处理已被中断")
        except PermissionError:
            error_msg = f"没有权限访问文件 {input_file} 或 {output_file}"
            logger.error(error_msg)
            print(f"错误: {error_msg}")
        except Exception as e:
            logger.error(f"多进程文件处理过程中发生错误: {str(e)}")
            logger.error(traceback.format_exc())
            print(f"错误: {str(e)}")

    def cutline(self, oiraw):
        return self.__cutline(oiraw)

def _cutline(lac, x):
    return lac.cutline(x)

def func_cutline(lac_x):
    """Convert `f([1,2])` to `f(1,2)` call."""
    return _cutline(*lac_x)
