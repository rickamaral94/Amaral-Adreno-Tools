import argparse
import hashlib
import json
import pathlib
import sys
import tempfile
import unittest
import zipfile

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "tools"))

import lab_package

PATCH = "tools/research/lab-tests/drawtest.c"
ELF = b"\x7fELF-test"


def sha(data):
    return hashlib.sha256(data).hexdigest()


class LabPackageTests(unittest.TestCase):
    def setUp(self):
        self.patch_dir = pathlib.Path(tempfile.mkdtemp(dir=lab_package.LABS, prefix="unittest-"))
        (self.patch_dir / "t.patch").write_text("lab\n")
        self.patch = (self.patch_dir / "t.patch").relative_to(lab_package.ROOT).as_posix()

    def tearDown(self):
        (self.patch_dir / "t.patch").unlink()
        self.patch_dir.rmdir()

    def build(self, directory):
        meta = {"schemaVersion": 1, "name": "Turnip Amaral 27.0.0-devel v5.10.20.2",
                "description": "Turnip Amaral 27.0.0-devel v5.10.20.2 · Vulkan 1.4.370",
                "packageVersion": "5.10.20.2", "driverVersion": "Vulkan 1.4.370"}
        archive = directory / "turnip_amaral_27.0.0-devel_v5.10.20.2.zip"
        with zipfile.ZipFile(archive, "w") as z:
            for name, data in (("libvulkan_freedreno.so", ELF),
                               ("meta.json", json.dumps(meta).encode())):
                z.writestr(zipfile.ZipInfo(name, date_time=(2026, 12, 27, 0, 0, 0)), data)
        (directory / "REPRODUCIBILITY_standard.txt").write_text(
            "reproducible=true\nindependent_builds=2\nvariant=standard\n"
            f"artifact={archive.name}\nartifact_sha256={sha(archive.read_bytes())}\n"
            f"elf_sha256={sha(ELF)}\n")

    def relabel(self, directory, patch):
        lab_package.relabel(argparse.Namespace(variant="standard", patch=patch, name="t1",
                                               source="0" * 40, dist=str(directory)))

    def test_patch_must_be_a_lab_patch(self):
        for bad in ("patches/0001-android-ndk-r29-compat.patch", PATCH,
                    "tools/research/lab-tests/../../../patches/0001-android-ndk-r29-compat.patch"):
            with self.assertRaises(SystemExit):
                lab_package.lab_patch(bad)

    def test_relabel_is_deterministic_and_marks_lab(self):
        patch = self.patch
        digests = []
        for _ in range(2):
            with tempfile.TemporaryDirectory() as tmp:
                directory = pathlib.Path(tmp)
                self.build(directory)
                self.relabel(directory, patch)
                out = directory / "turnip_amaral_27.0.0-devel_v5.10.20.2_lab-t1.zip"
                with zipfile.ZipFile(out) as z:
                    meta = json.loads(z.read("meta.json"))
                    self.assertEqual(z.read("libvulkan_freedreno.so"), ELF)
                self.assertEqual(meta["packageVersion"], "5.10.20.2-lab-t1")
                self.assertEqual(meta["description"], f'{meta["name"]} · {meta["driverVersion"]}')
                self.assertFalse((directory / "turnip_amaral_27.0.0-devel_v5.10.20.2.zip").exists())
                digests.append(sha(out.read_bytes()))
        self.assertEqual(digests[0], digests[1])

    def test_relabel_refuses_a_zip_without_matching_record(self):
        patch = self.patch
        with tempfile.TemporaryDirectory() as tmp:
            directory = pathlib.Path(tmp)
            self.build(directory)
            (directory / "REPRODUCIBILITY_standard.txt").write_text("reproducible=false\n")
            with self.assertRaises(SystemExit):
                self.relabel(directory, patch)


if __name__ == "__main__":
    unittest.main()
