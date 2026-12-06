# Google Maps ratings for the eating places (2026-12-05 she: 餐飲類的地圖標籤 slogan 後面加 Google 評分).
# Read from Google Maps on 2026-12-05. Shown on the map box after the slogan; update when re-checking shops.
RATING = {
 # Rome
 's_sorpasso': 4.4, 's_miscele': 4.4, 's_mercato': 4.4, 's_boccione': 4.2, 's_pompi': 4.2, 's_armando': 4.3, 's_peroni': 4.4,
 # Lucca
 's_gastone': 4.9, 's_parlascio': 4.6, 's_rosolo': 4.6,
 # Venice
 's_vagone': 4.6, 's_oppa': 4.5, 's_suso': 4.6, 's_suso2': 4.6, 's_saraceno': 4.6, 's_zemei': 4.5, 's_gallonetto': 4.9,
 's_natura': 4.5, 's_amorino': 3.9, 's_grom': 4.6, 's_nono': 4.2, 's_dalmoro': 4.6, 's_bistrot': 4.6, 's_friedland': 4.5,
 's_squero': 4.7, 's_farini': 4.4, 's_tremercanti': 4.5, 's_pontini': 4.4, 's_melaverde': 4.5, 's_nico': 3.9,
 's_ildoge': 4.5, 's_bacarogelato': 4.8, 's_ducale': 4.9, 's_fantasy': 4.6, 's_testo': 4.9,
 's_rosasalva': 4.1, 's_tonolo': 4.6, 's_dalmas': 4.3, 's_rizzardini': 4.7, 's_colussi': 4.7, 's_bonifacio': 4.7, 's_ballarin': 4.4,
 's_cicheto': 4.6, 's_cortesconta': 4.3, 's_frasca': 4.6, 's_marisa': 4.3, 's_alcovo': 4.5,
 's_almerca': 4.7, 's_domori': 4.4, 's_bancogiro': 4.2, 's_allarco': 4.7, 's_gislon': 4.4, 's_schiavi': 4.7, 's_timon': 4.4, 's_lele': 4.7, 's_riccio': 4.1, 's_vedova': 4.1, 's_diavolo': 4.2, 's_lollo': 4.4,
}

# 2026-12-05 she: 購物下分子分類. Kinds: 要訂位餐廳／免訂位餐廳／街頭小吃／外帶／甜點／購物／其他 (her rules 5–7: 其他 for anything unclear,
# a shop can be in several kinds = a list, 餐廳 split by whether you should book). Claude sorts new shops; she can move any.
_R, _F, _S, _T, _D, _B = '訂位餐廳', '餐廳', '街頭小吃', '外帶', '甜點', '購物'
KIND = {
 # Rome
 's_sordi': _B, 's_sermoneta': _B, 's_castroni': _B, 's_castroni_ott': _B, 's_raku': _B, 's_pantheonshops': _B,
 's_sorpasso': _R, 's_armando': _R, 's_miscele': _F, 's_peroni': _F,
 's_mercato': _S, 's_testaccio_mkt': _S, 's_boccione': _D, 's_pompi': [_D, _T],
 # Lucca
 's_gastone': _T, 's_parlascio': _F, 's_rosolo': _R,
 # Venice
 's_rizzo': _B, 's_vagone': _F, 's_oppa': _F, 's_saraceno': _F, 's_nono': _F, 's_bistrot': _R, 's_pontini': _R,
 's_zemei': [_F, _S], 's_squero': [_F, _S],
 's_dalmoro': _T, 's_friedland': _T, 's_farini': _T, 's_testo': _T,
 's_suso': _D, 's_suso2': _D, 's_gallonetto': _D, 's_natura': _D, 's_amorino': _D, 's_grom': _D, 's_tremercanti': _D,
 's_melaverde': _D, 's_nico': _D, 's_ildoge': _D, 's_bacarogelato': _D, 's_ducale': _D, 's_fantasy': _D,
 's_rosasalva': _D, 's_tonolo': _D, 's_dalmas': _D, 's_rizzardini': _D, 's_colussi': _D, 's_bonifacio': _D, 's_ballarin': _D,
 **{k: [_F, _S] for k in ('s_almerca', 's_domori', 's_bancogiro', 's_allarco', 's_gislon', 's_schiavi', 's_timon', 's_lele', 's_riccio', 's_vedova')}, 's_diavolo': _F, 's_lollo': [_T, _S],
 's_cicheto': _R, 's_cortesconta': _R, 's_frasca': _R, 's_marisa': _R, 's_alcovo': _R,
}
