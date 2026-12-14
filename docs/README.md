# Docs

Dokumentasi pengujian Pesenin.

```
docs/
|-- unit-integration/   # test case unit + integrasi (di-generate oleh gen_testcase.py)
|-- alpha/              # test case alpha (dikelola tim lain)
`-- beta/               # test case beta (dikelola tim lain)
```

## Unit & Integrasi

Dihasilkan otomatis dari test:

```bash
python gen_testcase.py
```

Hasil disimpan dengan **timestamp** agar tiap run ter-track, mis.
`unit-integration/testcase-20261214-160446.csv`. Kolomnya bergaya QA; status
diambil dari hasil eksekusi pytest.
