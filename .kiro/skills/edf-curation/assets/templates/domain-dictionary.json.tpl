{
  "_generado_por": "skill edf-curation v{{version_skill}} (CUR-TPL-08). Destino: {{ruta_domain_dictionary}}. Entradas ADITIVAS: no eliminar ni renombrar entradas existentes. NO DUPLICAR (HF-119, HF-123): el dictionary es compartido y Synthesis lo indexa por name; si un name ya existe, se conserva la entrada existente y no se agrega esta. Fusionar SOLO las entradas de fields[] en el diccionario real ({domain, version, fields}); source y eventType son metadatos de este fragmento. Formato verificado en la copia del motor (C-CUR-06, AUD-C1): cada campo lleva name y description; dataType (enum de oxygen-global, fuera del repo, por defecto STRING) y handler (por defecto LFP) los fija Synthesis.",
  "source": "{{Fuente}}",
  "eventType": {{output_event_type}},
  "fields": [
{{domain_dictionary_entradas}}
  ]
}
