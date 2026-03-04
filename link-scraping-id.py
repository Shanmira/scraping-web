from playwright.sync_api import sync_playwright
import pandas as pd

all_id = []
details = []

def handle_response(response):
    if "cari-sekolah" in response.url:
        json_data = response.json()
        all_id.extend([school["sekolah_id"] for school in json_data["data"]])

with sync_playwright() as p:
    browser = p.chromium.launch(headless=True)
    context = browser.new_context()
    page = context.new_page()
    request = context.request

    page.on("response", handle_response)
    # now paginate programmatically
    for i in range(18):
        page.goto(f"https://sekolah.data.kemendikdasmen.go.id/sekolah?kabupaten_kota=Kab.%20Tanjung%20Jabung%20Barat&page={i}&size=48")
        page.wait_for_load_state("networkidle")

    all_id = list(set(all_id))
    print(f"Total unique schools: {len(all_id)}")

    for sekolah_id in all_id:
        response = request.get(
        f"https://sekolah.data.kemendikdasmen.go.id/v1/sekolah-service/sekolah/full-detail/{sekolah_id}"
    )

        if response.status == 200:
            json_data = response.json()
            # get data from sekolah key 
            sekolah_list = json_data["data"]["sekolah"]
            # get data from kepala_sekolah key
            kepala_sekolah_list = json_data["data"].get("kepala_sekolah", [])
            nama_kepala = kepala_sekolah_list[0]["nama"] if kepala_sekolah_list else "-"
            # get data from operator_sekolah key
            operator_sekolah_list = json_data["data"].get("operator_sekolah", [])
            nama_operator = operator_sekolah_list[0]["nm_ops"] if operator_sekolah_list else "-"
            # get website data and clean it
            website = sekolah_list[0].get("website", "")
            website_clean = website if website and website != "http://" else "belum terisi"
            # get data jumlah_guru
            ptk = json_data["data"].get("ptk", [])
            jumlah_guru = (
                (ptk[0].get("ptk_guru_l", 0) or 0) +
                (ptk[0].get("ptk_guru_p", 0) or 0)
            ) if ptk else 0
            # get data murid
            murid = json_data["data"].get("rasio_siswa", [])
            rasio_rombel_rk_list = json_data["data"].get("rasio_rombel_ruang_kelas", []) 
            murid_l = murid[0]["jml_pd_l"] if murid else "-"
            murid_p = murid[0]["jml_pd_p"] if murid else "-"
            rombel = murid[0]["jml_rombel"] if murid else "-"
            rasio_siswa_rombel = murid[0]["rasio_siswa_rombel"] if murid else "-"
            rasio_rombel_rk = rasio_rombel_rk_list[0]["rasio_rombel_ruang_kelas"] if rasio_rombel_rk_list else "-"
            # get daya_tampung
            daya_tampung = json_data["data"].get("daya_tampung", [])
            daya_tampung_clean = daya_tampung if daya_tampung else "-"
            # get data ruangan
            ruang = json_data["data"].get("ruang", [])
            jumlah_ruang_kelas = (
                (ruang[0].get("ruang_kelas_baik", 0) or 0) +
                (ruang[0].get("ruang_kelas_rusak_ringan", 0) or 0)
            ) if ruang else 0
            jumlah_ruang_lab = (
                (ruang[0].get("laboratorium_bahasa_baik", 0) or 0) +
                (ruang[0].get("laboratorium_bahasa_rusak_ringan", 0) or 0) +
                (ruang[0].get("laboratorium_ipa_baik", 0) or 0) +
                (ruang[0].get("laboratorium_ipa_rusak_ringan", 0) or 0) +
                (ruang[0].get("laboratorium_ips_baik", 0) or 0) +
                (ruang[0].get("laboratorium_ips_rusak_ringan", 0) or 0) +
                (ruang[0].get("laboratorium_komputer_baik", 0) or 0) +
                (ruang[0].get("laboratorium_komputer_rusak_ringan", 0) or 0)
            ) if ruang else 0
            jumlah_ruang_perpustakaan = (
                (ruang[0].get("ruang_perpustakaan_baik", 0) or 0) +
                (ruang[0].get("ruang_perpustakaan_rusak_ringan", 0) or 0)
            ) if ruang else 0
            # get kurikulum
            kurikulum_list = json_data["data"].get("kurikulum", [])
            kurikulum = kurikulum_list[0]["kurikulum"] if kurikulum_list else "-"
            # get luas tanah
            luas_tanah = (
                (sekolah_list[0].get("luas_tanah_milik", 0) or 0) +
                (sekolah_list[0].get("luas_tanah_bukan_milik", 0) or 0)
            ) if sekolah_list else 0
            # get rasio siswa guru
            rasio_siswa_guru_list = json_data["data"].get("rasio_siswa_guru", [])
            rasio_siswa_guru = rasio_siswa_guru_list[0]["rasio_siswa_guru"] if rasio_siswa_guru_list else "-"
            # get Persentase Guru
            persentase_guru = json_data["data"].get("persentase_guru", [])
            p_guru = persentase_guru[0] if persentase_guru else {}

            persentase_guru_kualifikasi = p_guru.get('persentase_guru_klasifikasi') if p_guru.get("persentase_guru_klasifikasi") is not None else "-"
            persentase_guru_sertifikasi = p_guru.get('persentase_guru_sertifikasi') if p_guru.get("persentase_guru_sertifikasi") is not None else "-"
            persentase_guru_ASN = p_guru.get('persentase_guru_ASN') if p_guru.get("persentase_guru_ASN") is not None else "-"
            # get Persentase ruang kelas layak
            persentase_rk_layak = json_data["data"].get("persentase_ruang_kelas_layak", [])
            p_rk = persentase_rk_layak[0] if persentase_rk_layak else {}
            persentase_ruang_kelas_layak = p_rk.get('rasio') if p_rk.get("rasio") is not None else "-"
            # form alamat lengkap
            alamat_parts = [
                sekolah_list[0].get("alamat_jalan", ""),
                sekolah_list[0].get("kecamatan", ""),
                sekolah_list[0].get("kabupaten", ""),
                sekolah_list[0].get("provinsi", "")
            ]
            alamat_lengkap = ", ".join([part for part in alamat_parts if part])


            if sekolah_list:
                sekolah = sekolah_list[0]

                details.append({
                    "Nama Sekolah": sekolah.get("nama"),
                    "Akreditasi": sekolah.get("akreditasi"),
                    "Alamat": alamat_lengkap,
                    "Lintang": sekolah.get("lintang"),
                    "Bujur": sekolah.get("bujur"),
                    "Status": sekolah.get("status_sekolah"),
                    "NPSN": sekolah.get("npsn"),
                    "Bentuk Pendidikan": sekolah.get("bentuk_pendidikan"),
                    "Kepala Sekolah": nama_kepala,
                    "Operator Sekolah": nama_operator,
                    "Nomor Telepon": sekolah.get("nomor_telepon"),
                    "Email": sekolah.get("email"),
                    "Website": website_clean,
                    "Yayasan Pengelola": sekolah.get("yayasan"),
                    "Jumlah Guru": jumlah_guru,
                    "Jumlah Siswa Laki-Laki": murid_l,
                    "Jumlah Siswa Perempuan": murid_p,
                    "Jumlah Rombel": rombel,
                    "Daya Tampung Siswa": daya_tampung_clean,
                    "Jumlah Ruang Kelas": jumlah_ruang_kelas,
                    "Jumlah Ruang Lab": jumlah_ruang_lab,
                    "Jumlah Ruang Perpustakan": jumlah_ruang_perpustakaan,
                    "Kurikulum": kurikulum,
                    "Penyelenggaraan": sekolah.get("waktu_penyelenggaraan"),
                    "Semester Data": sekolah.get("semester_keterangan"),
                    "Akses Internet": sekolah.get("akses_internet"),
                    "Sumber Listrik": sekolah.get("sumber_listrik"),
                    "Daya Listrik": sekolah.get("daya_listrik"),
                    "Luas Tanah (m^2)": luas_tanah,
                    "Rasio Siswa Rombel": rasio_siswa_rombel,
                    "Rasio Rombel Ruang Kelas": rasio_rombel_rk,
                    "Rasio Siswa Guru": rasio_siswa_guru,
                    "Persentase Guru Kualifikasi (%)": persentase_guru_kualifikasi,
                    "Persentase Guru Sertifikasi (%)": persentase_guru_sertifikasi,
                    "Persentase Guru ASN (%)": persentase_guru_ASN,
                    "Persentase Ruang Kelas Layak (%)": persentase_ruang_kelas_layak,
                })

        page.wait_for_timeout(400)

    browser.close()

df = pd.json_normalize(details)
df.to_excel("detail_sekolah.xlsx", index=False)
