import json, sys
P=json.load(open('/tmp/pages.json'))
k, bid, burl, eid = sys.argv[1], sys.argv[2], sys.argv[3], sys.argv[4]
p=P[k]; seo=p['seo']
img=f'<img class="alignnone wp-image-{bid}" src="{burl}" alt="{p["alt"]}" width="1080" height="720" />'
meta={"info_smn_top_content":img,"_info_smn_top_content":"field_627b5f24c7409",
 "info_smn_taking_cls":"1","_info_smn_taking_cls":"field_6200eace06b29",
 "info_smn_classes_text":"受講受付中","_info_smn_classes_text":"field_62830fe57ea14",
 "info_smn_button_label":"視聴登録はこちらから","_info_smn_button_label":"field_6347cedd34c1a",
 "info_smn_shortcode":p['reg'],"_info_smn_shortcode":"field_627dd592778c4",
 "info_smn":"","_info_smn":"field_6200e78c8b679",
 "se_title":p['title'],"_se_title":"field_627b8ed427768",
 "se_content":"日時："+p['when'],"_se_content":"field_627b8efd27769",
 "the_page_seo_title":seo['title'],"the_page_meta_description":seo['meta'],"the_page_meta_keywords":", ".join(seo['keywords']),
 "_yoast_wpseo_title":seo['title']+" %%sep%% %%sitename%%","_yoast_wpseo_metadesc":seo['meta'],"_yoast_wpseo_focuskw":seo['kw'],
 "_yoast_wpseo_primary_seminar_cat":"306","_thumbnail_id":eid}
mj=json.dumps(meta,ensure_ascii=False)
assert "'" not in mj
print(f"post create --post_type=seminar --post_status=draft --post_title='{p['title']}' --post_name={p['slug']} --post_content='{p['content']}' --meta_input='{mj}' --tax_input='{{\"seminar_cat\":[306]}}' --porcelain")
