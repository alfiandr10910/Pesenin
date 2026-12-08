import unittest

from user_service.errors import DuplicateError, NotFoundError, ValidationError
from user_service.repository import UserProfileRepository
from user_service.service import UserService
from user_service.validators import validate_registration

MHS = dict(nim="2613693", nama_lengkap="Budi", nomor_telepon="081234567890")
TNT = dict(nama_toko="Kantin Bu Ani", nama_pemilik="Ani", nomor_kontak="081298765432",
           deskripsi_toko="Nasi dan lauk")


class UserServiceTest(unittest.TestCase):
    def setUp(self):
        self.service = UserService(UserProfileRepository(None))

    def test_register_mahasiswa(self):
        u = self.service.register_mahasiswa(MHS)
        self.assertEqual(u["role"], "mahasiswa")
        self.assertEqual(u["profile"]["nim"], "2613693")
        self.assertEqual(set(u), {"id", "role", "profile"})

    def test_register_tenant(self):
        u = self.service.register_tenant(TNT)
        self.assertEqual(u["role"], "tenant")
        self.assertEqual(u["profile"]["nama_toko"], "Kantin Bu Ani")

    def test_validasi_mahasiswa_gagal(self):
        with self.assertRaises(ValidationError) as cm:
            self.service.register_mahasiswa({**MHS, "nim": "abc", "nomor_telepon": "123"})
        self.assertIn("nim", cm.exception.errors)
        self.assertIn("nomor_telepon", cm.exception.errors)

    def test_validasi_tenant_gagal(self):
        with self.assertRaises(ValidationError) as cm:
            self.service.register_tenant({**TNT, "nama_toko": ""})
        self.assertIn("nama_toko", cm.exception.errors)

    def test_validasi_kredensial_gagal(self):
        errors = validate_registration(
            dict(role="mahasiswa", email="bukan-email", password="123")
        )
        self.assertIn("email", errors)
        self.assertIn("password", errors)

    def test_validasi_role_gagal(self):
        errors = validate_registration(
            dict(role="admin", email="a@mail.com", password="rahasia123")
        )
        self.assertIn("role", errors)

    def test_validasi_kredensial_valid(self):
        errors = validate_registration(
            dict(role="tenant", email="a@mail.com", password="rahasia123")
        )
        self.assertEqual(errors, {})

    def test_duplikat_nim(self):
        self.service.register_mahasiswa(MHS)
        with self.assertRaises(DuplicateError):
            self.service.register_mahasiswa({**MHS, "nama_lengkap": "Budi Lain"})

    def test_get_profile(self):
        u = self.service.register_mahasiswa(MHS)
        self.assertEqual(self.service.get_profile(u["id"])["id"], u["id"])

    def test_get_profile_tidak_ada(self):
        with self.assertRaises(NotFoundError):
            self.service.get_profile("tidak-ada")

    def test_get_profile_by_nim(self):
        self.service.register_mahasiswa(MHS)
        self.assertEqual(self.service.get_profile_by_nim("2613693")["profile"]["nim"], "2613693")
        with self.assertRaises(NotFoundError):
            self.service.get_profile_by_nim("0000000")


if __name__ == "__main__":
    unittest.main()
