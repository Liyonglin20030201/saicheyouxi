"""
测试脚本 - 验证游戏核心功能
"""
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

print("=" * 60)
print("赛车改装冠军赛 - 核心功能测试")
print("=" * 60)

print("\n1. 测试数据模型...")
try:
    from src.models.car import Car, AICar
    from src.models.track import Track
    from src.models.weather import Weather
    from src.models.game_state import GameState, GameData
    from src.models.championship import Championship, Team
    from src.models.parts import Part, PartsInventory
    
    car = Car()
    print(f"   赛车模型 - 默认马力: {car.get_effective_hp()} HP")
    print(f"   赛车模型 - 默认极速: {car.get_max_speed():.1f} km/h")
    
    ai_car = AICar()
    print(f"   AI赛车模型 - AI技能: {ai_car.ai_skill}")
    
    tracks = Track.create_default_tracks()
    print(f"   赛道模型 - 默认赛道数量: {len(tracks)}")
    for t in tracks:
        print(f"      - {t.name} ({t.length_km}km)")
    
    weather = Weather.generate_random()
    print(f"   天气模型 - 随机天气: {weather.get_name()}, 路面: {weather.get_surface_name()}")
    
    game_data = GameData()
    print(f"   游戏状态 - 初始状态: {game_data.current_state}")
    
    print("   ✓ 数据模型测试通过")
except Exception as e:
    print(f"   ✗ 数据模型测试失败: {e}")
    import traceback
    traceback.print_exc()

print("\n2. 测试核心模块...")
try:
    from src.modules.setup_manager import SetupManager, ParameterType
    from src.modules.lap_time_calculator import LapTimeCalculator
    from src.modules.tire_wear_simulator import TireWearSimulator
    from src.modules.fuel_calculator import FuelCalculator
    from src.modules.data_manager import DataManager
    
    car = Car()
    setup = SetupManager(car)
    print(f"   调校模块 - 当前参数: 引擎等级{car.engine_hp}, 变速箱等级{car.gear_ratio}")
    stats = setup.get_effective_stats()
    print(f"   调校模块 - 性能预估: {stats['effective_hp']:.0f}HP, {stats['max_speed']:.1f}km/h")
    
    track = Track.create_default_tracks()[0]
    weather = Weather()
    
    lap_calc = LapTimeCalculator(track, weather)
    lap_time = lap_calc.calculate_lap_time(car)
    print(f"   圈速计算 - 预估圈速: {lap_time:.2f}秒")
    
    tire_sim = TireWearSimulator(weather)
    tire_info = tire_sim.get_tire_comparison()
    print(f"   轮胎模拟 - 可用轮胎: {len(tire_info)}种")
    
    fuel_calc = FuelCalculator(track, weather)
    consumption = fuel_calc.calculate_lap_consumption(car)
    print(f"   燃油计算 - 每圈消耗: {consumption:.2f}升")
    
    data_mgr = DataManager()
    standings = data_mgr.get_championship_standings()
    print(f"   数据管理 - 车队数量: {len(standings)}")
    
    print("   ✓ 核心模块测试通过")
except Exception as e:
    print(f"   ✗ 核心模块测试失败: {e}")
    import traceback
    traceback.print_exc()

print("\n3. 测试pygame UI组件...")
try:
    import pygame
    pygame.init()
    
    from src.ui.widgets import Button, Label, ProgressBar
    from src.core.game import Game
    
    print(f"   Pygame版本: {pygame.version.ver}")
    
    print("   ✓ UI组件导入成功")
    pygame.quit()
except Exception as e:
    print(f"   ✗ UI组件测试失败: {e}")
    import traceback
    traceback.print_exc()

print("\n" + "=" * 60)
print("测试完成！")
print("=" * 60)

print("\n游戏运行方式:")
print("  python main.py")
print("\n控制方式:")
print("  W / ↑ : 加速")
print("  S / ↓ : 刹车")
print("  A / ← : 左转")
print("  D / → : 右转")
print("  Q : 降挡")
print("  E : 升挡")
print("  P : 暂停")
print("  ESC : 返回菜单/退出")
