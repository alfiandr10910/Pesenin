import time
import unittest

from auth_service.errors import (DuplicateError, ForbiddenError,
                                 InvalidCredentialsError, TokenError, ValidationError)
from auth_service.repository import UserRepository
from auth_service.service import AuthService
from auth_service.token_service import TokenService

MHS = dict(nim="2613693", nama_lengkap="Budi", nomor_telepon="081234567890",
           email="Budi@mail.com", password="rahasia123")
TNT = dict(nama_toko="Kantin Bu Ani", nama_pemilik="Ani", nomor_kontak="081298765432",
           deskripsi_toko="Nasi dan lauk", email="ani@mail.com", password="rahasia123")


class AuthTest(unittest.TestCase):
    def setUp(self):
        self.auth = AuthService(UserRepository(None), TokenService("secret-test"))

    def test_register_dan_login(self):
        u = self.auth.register_mahasiswa(MHS)
        self.assertNotIn("password_hash", u)
        hasil = self.auth.login("budi@mail.com", "rahasia123")
        self.assertEqual(self.auth.authenticate(hasil["access_token"])["role"], "mahasiswa")

    def test_validasi_gagal(self):
        with self.assertRaises(ValidationError) as cm:
            self.auth.register_mahasiswa({**MHS, "nim": "abc", "password": "123"})
        self.assertIn("nim", cm.exception.errors)
        self.assertIn("password", cm.exception.errors)

    def test_duplikat(self):
        self.auth.register_mahasiswa(MHS)
        with self.assertRaises(DuplicateError):
            self.auth.register_mahasiswa(MHS)

    def test_login_salah(self):
        self.auth.register_tenant(TNT)
        with self.assertRaises(InvalidCredentialsError):
            self.auth.login("ani@mail.com", "salahbanget1")
        with self.assertRaises(InvalidCredentialsError):
            self.auth.login("tidakada@mail.com", "rahasia123")

    def test_otorisasi_per_peran(self):
        self.auth.register_mahasiswa(MHS); self.auth.register_tenant(TNT)
        t_mhs = self.auth.login("budi@mail.com", "rahasia123")["access_token"]
        t_tnt = self.auth.login("ani@mail.com", "rahasia123")["access_token"]
        self.auth.authorize(t_tnt, "menu:kelola")
        self.auth.authorize(t_mhs, "pesanan:buat")
        with self.assertRaises(ForbiddenError):
            self.auth.authorize(t_mhs, "menu:kelola")
        with self.assertRaises(ForbiddenError):
            self.auth.authorize(t_tnt, "pesanan:buat")

    def test_token_dirusak_atau_kedaluwarsa(self):
        self.auth.register_mahasiswa(MHS)
        token = self.auth.login("budi@mail.com", "rahasia123")["access_token"]
        with self.assertRaises(TokenError):
            self.auth.authenticate(token[:-3] + "xxx")
        cepat = TokenService("secret-test", ttl_seconds=-1)
        with self.assertRaises(TokenError):
            cepat.verify(cepat.create("x", "tenant"))


if __name__ == "__main__":
    unittest.main()
