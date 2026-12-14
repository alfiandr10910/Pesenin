# Docs

Catatan pengujian buat **Pesenin**.

```
docs/
|-- unit-integration/ # hasil test unit & integrasi (dibuat lewat gen_testcase.py)
|-- alpha/            # test case alpha (pegangan tim lain)
`-- beta/             # test case beta (pegangan tim lain)
```

## Unit & Integrasi

Di-generate otomatis pakai:

```bash
python gen_testcase.py
```

Hasilnya disimpan dengan **timestamp** agar mudah dilacak, contoh
`unit-integration/testcase-20261214-160446.csv`. Kolomnya bergaya QA; statusnya
diambil dari output pytest.
