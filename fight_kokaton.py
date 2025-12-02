import os
import random
import sys
import time
import pygame as pg
import math


WIDTH = 1100  # ゲームウィンドウの幅
HEIGHT = 650  # ゲームウィンドウの高さ
NUM_OF_BOMBS = 5  # 爆弾の数
os.chdir(os.path.dirname(os.path.abspath(__file__)))


def check_bound(obj_rct: pg.Rect) -> tuple[bool, bool]:
    """
    オブジェクトが画面内or画面外を判定し，真理値タプルを返す関数
    引数：こうかとんや爆弾，ビームなどのRect
    戻り値：横方向，縦方向のはみ出し判定結果（画面内：True／画面外：False）
    """
    yoko, tate = True, True
    if obj_rct.left < 0 or WIDTH < obj_rct.right:
        yoko = False
    if obj_rct.top < 0 or HEIGHT < obj_rct.bottom:
        tate = False
    return yoko, tate


class Bird:
    """
    ゲームキャラクター（こうかとん）に関するクラス
    """
    delta = {  # 押下キーと移動量の辞書
        pg.K_UP: (0, -5),
        pg.K_DOWN: (0, +5),
        pg.K_LEFT: (-5, 0),
        pg.K_RIGHT: (+5, 0),
    }
    img0 = pg.transform.rotozoom(pg.image.load("fig/3.png"), 0, 0.9)
    img = pg.transform.flip(img0, True, False)  # デフォルトのこうかとん（右向き）
    imgs = {  # 0度から反時計回りに定義
        (+5, 0): img,  # 右
        (+5, -5): pg.transform.rotozoom(img, 45, 0.9),  # 右上
        (0, -5): pg.transform.rotozoom(img, 90, 0.9),  # 上
        (-5, -5): pg.transform.rotozoom(img0, -45, 0.9),  # 左上
        (-5, 0): img0,  # 左
        (-5, +5): pg.transform.rotozoom(img0, 45, 0.9),  # 左下
        (0, +5): pg.transform.rotozoom(img, -90, 0.9),  # 下
        (+5, +5): pg.transform.rotozoom(img, -45, 0.9),  # 右下
    }

    def __init__(self, xy: tuple[int, int]):
        """
        こうかとん画像Surfaceを生成する
        引数 xy：こうかとん画像の初期位置座標タプル
        """
        self.img = __class__.imgs[(+5, 0)]
        self.rct: pg.Rect = self.img.get_rect()
        self.rct.center = xy
        # 💥 イニシャライザ：こうかとんの向きを表すタプルself.dire=(+5,0)を定義
        self.dire: tuple[int, int] = (+5, 0) # 初期状態は右向き

    def change_img(self, num: int, screen: pg.Surface):
        """
        こうかとん画像を切り替え，画面に転送する
        引数1 num：こうかとん画像ファイル名の番号
        引数2 screen：画面Surface
        """
        self.img = pg.transform.rotozoom(pg.image.load(f"fig/{num}.png"), 0, 0.9)
        screen.blit(self.img, self.rct)

    def update(self, key_lst: list[bool], screen: pg.Surface):
        """
        押下キーに応じてこうかとんを移動させる
        引数1 key_lst：押下キーの真理値リスト
        引数2 screen：画面Surface
        """
        sum_mv = [0, 0]
        for k, mv in __class__.delta.items():
            if key_lst[k]:
                sum_mv[0] += mv[0]
                sum_mv[1] += mv[1]
        self.rct.move_ip(sum_mv)
        if check_bound(self.rct) != (True, True):
            self.rct.move_ip(-sum_mv[0], -sum_mv[1])
        if not (sum_mv[0] == 0 and sum_mv[1] == 0):
            self.img = __class__.imgs[tuple(sum_mv)]
            # 💥 updateメソッド：合計移動量sum_mvが[0,0]でない時，self.direをsum_mvの値で更新
            self.dire = tuple(sum_mv) 

        screen.blit(self.img, self.rct)


class Beam:
    """
    こうかとんが放つビームに関するクラス
    """ 

    # ビーム画像の読み込みはクラス変数として定義(コメントにより変更しようとしたがエラーが起きてしまうため変更なし) 
    img = pg.image.load(f"fig/beam.png")

    def __init__(self, bird:"Bird"):
        """
        ビーム画像Surfaceを生成し、こうかとんの向きに合わせて速度と回転を設定する
        引数 bird：ビームを放つこうかとん（Birdインスタンス）
        """
        

        # 💥 Birdのdireにアクセスし，こうかとんが向いている方向をvx, vyに代入
        self.vx, self.vy = bird.dire
        
        # math.atan2(-vy, vx)で，直交座標(x, -y)から極座標の角度Θに変換
        # math.degrees(Θ)で弧度法から度数法に変換し，rotozoomで回転
        angle = math.degrees(math.atan2(-self.vy, self.vx))
        self.img = pg.transform.rotozoom(__class__.img, angle, 1.0) # 画像を回転
        
        self.rct = self.img.get_rect() 
        
        # 💥 こうかとんのrctのwidthとheightおよび向いている方向を考慮した初期配置
        # ビームの中心横座標＝こうかとんの中心横座標 ＋ こうかとんの横幅 * ビームの横速度/5
        self.rct.centerx = bird.rct.centerx + (bird.rct.width * self.vx) // 5 
        # ビームの中心縦座標＝こうかとんの中心縦座標 ＋ こうかとんの高さ * ビームの縦速度/5
        self.rct.centery = bird.rct.centery + (bird.rct.height * self.vy) // 5

    def update(self, screen: pg.Surface):
        """
        ビームを速度ベクトルself.vx, self.vyに基づき移動させる
        引数 screen：画面Surface
        """
        self.rct.move_ip(self.vx, self.vy)
        screen.blit(self.img, self.rct)
        

class Bomb:
# ... (Bomb クラスの定義は変更なし)
    """
    爆弾に関するクラス
    """
    def __init__(self, color: tuple[int, int, int], rad: int):
        """
        引数に基づき爆弾円Surfaceを生成する
        引数1 color：爆弾円の色タプル
        引数2 rad：爆弾円の半径
        """
        self.img = pg.Surface((2*rad, 2*rad))
        pg.draw.circle(self.img, color, (rad, rad), rad)
        self.img.set_colorkey((0, 0, 0))
        self.rct = self.img.get_rect()
        self.rct.center = random.randint(0, WIDTH), random.randint(0, HEIGHT)
        self.vx, self.vy = +5, +5

    def update(self, screen: pg.Surface):
        """
        爆弾を速度ベクトルself.vx, self.vyに基づき移動させる
        引数 screen：画面Surface
        """
        yoko, tate = check_bound(self.rct)
        if not yoko:
            self.vx *= -1
        if not tate:
            self.vy *= -1
        self.rct.move_ip(self.vx, self.vy)
        screen.blit(self.img, self.rct)


class Score:
# ... (Score クラスの定義は変更なし)
    """
    ゲームのスコアを管理・表示するクラス
    """
    def __init__(self):
        # フォントの設定
        try:
            self.font = pg.font.SysFont("hgp創英角ﾎﾟｯﾌﾟ体", 30)
        except:
            self.font = pg.font.SysFont(None, 30)  
            
        # 文字色の設定：青
        self.color = (0, 0, 255)
        # スコアの初期値
        self.value = 0
        # 表示座標の初期設定
        self.pos_x = 100
        self.pos_y = HEIGHT - 50 
        
        # 初期Surfaceの生成
        text = f"スコア: {self.value}"
        self.img = self.font.render(text, 0, self.color)
        self.rct = self.img.get_rect(topleft=(self.pos_x, self.pos_y))

    def update(self, screen: pg.Surface):
        """
        現在のスコアを描画する
        引数 screen：画面Surface
        """
        # 現在のスコアを表示させる文字列Surfaceの生成 (文字列は「スコア」)
        text = f"スコア: {self.value}"
        self.img = self.font.render(text, 0, self.color)
        
        self.rct = self.img.get_rect(topleft=(self.pos_x, self.pos_y))
        
        # スクリーンにblit
        screen.blit(self.img, self.rct)


class Explosion:
# ... (Explosion クラスの定義は変更なし)
    """
    爆弾が撃墜されたときの爆発エフェクトに関するクラス
    """
    def __init__(self, bomb: "Bomb", life: int):
        """
        爆発エフェクト用Surfaceを生成する
        引数1 bomb：爆発した爆弾（Bombインスタンス）
        引数2 life：爆発の表示時間（フレーム数）
        """
        # 元のexplosion.gifを読み込み、左右反転したものも作成
        img = pg.image.load("fig/explosion.gif")
        self.imgs: list[pg.Surface] = [
            img,
            pg.transform.flip(img, True, False)  # 左右反転
        ]
        
        # 爆発した爆弾のrct.centerに座標を設定
        self.rct: pg.Rect = self.imgs[0].get_rect()
        self.rct.center = bomb.rct.center
        
        # 表示時間（爆発時間）を設定
        self.life = life

    def update(self, screen: pg.Surface):
        """
        爆発を描画し、表示時間を減算する
        引数 screen：画面Surface
        """
        # 爆発経過時間lifeを１減算
        self.life -= 1
        
        # 爆発経過時間lifeが正なら、Surfaceリストを交互に切り替えて爆発を演出
        if self.life > 0:
            # lifeが偶数か奇数かで画像を切り替える
            img_index = self.life % 2
            screen.blit(self.imgs[img_index], self.rct)


def main():
# ... (main 関数内の処理は変更なし)
    pg.display.set_caption("たたかえ！こうかとん")
    screen = pg.display.set_mode((WIDTH, HEIGHT))    
    bg_img = pg.image.load("fig/pg_bg.jpg")
    bird = Bird((300, 200))
    bombs = [Bomb((255, 0, 0), 10) for _ in range(NUM_OF_BOMBS)]
    
    # Beamクラスのインスタンスを複数扱うための空のリスト
    beams: list[Beam] = []  
    
    # Explosionインスタンス用の空リスト
    explosions: list[Explosion] = [] 
    
    score = Score()
    score.pos_y = HEIGHT - 50 
    
    clock = pg.time.Clock()
    tmr = 0
    
    while True:
        for event in pg.event.get():
            if event.type == pg.QUIT:
                return
            if event.type == pg.KEYDOWN and event.key == pg.K_SPACE:
                # スペースキー押下でBeamインスタンス生成，リストにappend
                beams.append(Beam(bird))  
                
        screen.blit(bg_img, [0, 0])
        
        # こうかとんと爆弾の衝突判定（ゲームオーバー）
        for bomb in bombs:
            if bird.rct.colliderect(bomb.rct):
                bird.change_img(8, screen)
                fonto = pg.font.Font(None, 80)
                txt = fonto.render("Game Over", True, (255, 0, 0))
                screen.blit(txt, [WIDTH//2-150, HEIGHT//2])             
                pg.display.update()
                time.sleep(1)
                return
        
        
        # ビームと爆弾の衝突判定
        for i, beam in enumerate(beams):
            if beam is None:
                continue
            
            for j, bomb in enumerate(bombs):
                if bomb is None:
                    continue
                
                if beam.rct.colliderect(bomb.rct):
                    # 衝突した要素をNoneにし、Explosionを生成
                    explosions.append(Explosion(bomb, 20)) # 爆発エフェクトの生成
                    
                    beams[i] = None
                    bombs[j] = None
                    
                    score.value += 1 # スコアアップ
                    
                    bird.change_img(6, screen)
                    pg.display.update()
                    break 
            
        
        # リストの要素がNoneでないものだけのリストに更新 (ビームと爆弾)
        beams = [beam for beam in beams if beam is not None]
        bombs = [bomb for bomb in bombs if bomb is not None]

        
        # 画面の範囲外に出たビームをリストから削除する
        beams_in_screen = []
        for beam in beams:
            yoko, tate = check_bound(beam.rct)
            if yoko and tate:
                beams_in_screen.append(beam)
                
        beams = beams_in_screen

        # lifeが0より大きいExplosionインスタンスだけのリストにする
        explosions = [exp for exp in explosions if exp.life > 0]


        key_lst = pg.key.get_pressed()
        bird.update(key_lst, screen)
        
        # beams リストの全ビームを更新
        for beam in beams:
            beam.update(screen)  
            
        # 爆弾を更新
        for bomb in bombs:
            bomb.update(screen)

        # 爆発エフェクトを描画
        for exp in explosions:
            exp.update(screen)
            
        # スコアを描画
        score.update(screen)

        pg.display.update()
        tmr += 1
        clock.tick(50)


if __name__ == "__main__":
    pg.init()
    main()
    pg.quit()
    sys.exit()