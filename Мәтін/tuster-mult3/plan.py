"""Scenes: (picture id, [(text, event, effect after the line, pause after it)]). event: int=item pops in, 'word','found','arc0-5', or dance move"""
def col(name,Name,a,b,c):
    return [(f'{Name} түс!','word','shine',.55)]+[(f'Мынау — {x}.',k,s,1.15) for k,(x,s) in enumerate((a,b,c))]+[(f'Бәрі {name}!',None,None,.6),(f'Қайталашы: {name}!',None,'peepup',2.0)]
def game(name,ans):return [(f'{name} зат қайда?','word','tick',3.4),(f'Міне, {ans}!','found','tada',1.5)]
def dance(*l):return [(x,mv,None,2.0) for x,mv in l]
P=[('hi',[('Сәлем, достар!','word',None,.6),('Бүгін түстерді үйренеміз!',0,'cheep2',.9),('Кеттік!',1,'croak2',.9)]),
('red',col('қызыл','Қызыл',('алма','crunch'),('құлпынай','chomp'),('қоңыз','buzz'))),
('yellow',col('сары','Сары',('балапан','cheep'),('банан','slidedown'),('күн','shine'))),
('dance',dance(('Билейік!','groove'),('Қол шапалақтайық!','clap'),('Секірейік!','jump'))),
('blue',col('көк','Көк',('доп','boing2'),('шар','squeak'),('көбелек','flut'))),
('green',col('жасыл','Жасыл',('бақа','croak2'),('қияр','crunch'),('жапырақ','slide'))),
('dance',dance(('Тағы билейік!','groove'),('Қол бұлғайық!','wave'),('Айналайық!','spin'))),
('orange',col('қызғылт сары','Қызғылт сары',('апельсин','chomp'),('сәбіз','crunch'),('асқабақ','boing'))),
('purple',col('күлгін','Күлгін',('жүзім','chomp'),('баялды','slidedown'),('гүл','shine'))),
('game1',game('Қызыл','қызыл алма')),('game2',game('Жасыл','жасыл бақа')),('game3',game('Сары','сары банан')),
('bow',[('Қызыл!','arc0','pop',.45),('Қызғылт сары!','arc1','pop',.45),('Сары!','arc2','pop',.45),('Жасыл!','arc3','pop',.45),('Көк!','arc4','pop',.45),('Күлгін!','arc5','shine',.8),('Алты түсті үйрендік!',None,'clap',1.6)]),
('dance',dance(('Билейік!','groove'),('Қол шапалақтайық!','clap'),('Жарайсың!','jump'))),
('bye',[('Сау бол, досым!',None,'cheep2',.7),('Келесіде кездескенше!',None,'shine',2.0)])]
import hashlib
fn=lambda x:'.matin/tuster3/v/'+hashlib.md5(x.encode()).hexdigest()[:10]
TEXTS=list(dict.fromkeys(x for _,l in P for x,*_ in l))
