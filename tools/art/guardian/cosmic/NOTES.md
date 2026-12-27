# cosmic (เจ้าแห่งจักรวาล) — ขั้นที่ 2: ร่าง + ผิว + กระดูก (ยังไม่มีท่า)
สร้างใหม่: `python build.py` → `cosmic.blend` · ภาพตรวจ: `python shots.py stage|pose|low|close` (ตั้ง O, REF)

- ตาข่าย: `cosmic_h`, `cosmic_l` ใช้กระดูก `rig` และภาพชุดเดียวกัน `cosmic_color/_normal/_glow/_rough/_metal` (2048)
- วงแหวนเป็นวัตถุแยก ผูกกระดูก: `ring1` `ring2` `ring3` (ตัวเบา `ring1_l` `ring2_l` `ring3_l`) จุดกำเนิด = ศูนย์กลางวง
- ความโปร่งผ้า: `thin_top` .55 · `thin_mid` .65 · `thin_low` .76 · `thin_front` .92
- กระดูกมือ `wrist.R/L` · หัว `head` (`crown` เป็นลูก, `jaw` หลอก) · แก้วอก: กระดูก `chest`
- นิ้ว `index1-3` `mid1-3` `pinky1-3` (นาง+ก้อย) `thumb1-3` ต่อข้าง · ผ้า `cape1-5` `ribbon1-4` ต่อข้าง · `front1-3`
- แกนหมุนวง = ทิศหัว→หางของกระดูก `ringN`
- ทำท่า: วงแหวนต้องเอียงหลบแขน (ดู `fit_rings` ใน shots.py)
