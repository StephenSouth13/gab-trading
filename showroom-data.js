(() => {
  "use strict";

  const vietTienRoom = {
    id: "doan-viet-tien",
    name: "Đoàn Việt Tiến",
    role: "HỌA SĨ · KỶ LỤC GIA THẾ GIỚI",
    discipline: "Hội họa",
    theme: "art",
    portraitUrl: "record/evidence/doan-viet-tien-avatar.webp",
    modelUrl: null,
    modelScale: 1,
    modelPosition: [0, .76, 4],
    roomTitle: "Triển lãm Đoàn Việt Tiến",
    recordTitle: "Họa sĩ đầu tiên trên thế giới trình diễn vẽ tranh ngược kính kết hợp ứng tác và hát vọng cổ",
    biography: "Họa sĩ Đoàn Việt Tiến được ghi nhận với kỹ thuật Tâm Pháp Họa Ngược Kính. Phòng trưng bày giới thiệu các tác phẩm và tư liệu đã cung cấp cho showroom GAB.",
    status: "published",
    artworks: [
      {
        title: "Chân dung Fidel Castro",
        category: "Chân dung ngược kính",
        description: "Chân dung nhà lãnh đạo Cuba Fidel Castro, thể hiện bằng kỹ thuật vẽ ngược trên kính đặc trưng của họa sĩ.",
        medium: "Sơn dầu · Kính cường lực",
        image: "https://imagevietnam.vnanet.vn//MediaUpload/Org/2026/02/06/doanviettien196-9-25-3.jpg"
      },
      {
        title: "Chủ tịch Hồ Chí Minh",
        category: "Chân dung lịch sử",
        description: "Chân dung lịch sử được thể hiện qua những lớp màu và nét vẽ từ mặt sau tấm kính.",
        medium: "Tâm Pháp Họa · Chất liệu kính",
        image: "https://file.qdnd.vn/data/images/13/2019/08/10/tvtuongvy/22%201.jpg?dpi=150&quality=100&w=575"
      },
      {
        title: "Sắc màu tâm thức",
        category: "Trừu tượng",
        description: "Những mảng màu giàu chuyển động, gợi nhắc nhịp điệu và trực giác trong thực hành hội họa ngược kính.",
        medium: "Sơn dầu ngược kính · Trừu tượng",
        image: "https://imagevietnam.vnanet.vn//MediaUpload/Org/2026/02/06/doanviettien156-9-22-36.jpg"
      },
      {
        title: "Hoa quỳnh đỏ",
        category: "Hoa & phong cảnh",
        description: "Sắc đỏ nổi bật tạo một điểm nhấn tĩnh lặng, giàu chất thơ trong không gian trưng bày.",
        medium: "Sơn dầu trên kính",
        image: "https://images2.thanhnien.vn/528068263637045248/2023/2/25/9a-doan-viet-tien-1-1677332674431649357707.jpg"
      },
      {
        title: "Lá xanh & sương sớm",
        category: "Hoa & phong cảnh",
        description: "Vẻ dịu nhẹ của thiên nhiên phương Nam qua sắc xanh và những lớp màu trong trẻo.",
        medium: "Tâm Pháp Họa Ngược Kính",
        image: "https://imagevietnam.vnanet.vn//MediaUpload/Org/2023/03/10/kp-510-15-3-9.jpg"
      },
      {
        title: "Khai sắc",
        category: "Bộ sưu tập GAB",
        description: "Một góc nhìn về hành trình sáng tác của họa sĩ Đoàn Việt Tiến, được giới thiệu trong bộ sưu tập nghệ thuật GAB.",
        medium: "Ấn phẩm nghệ thuật",
        image: "https://imagevietnam.vnanet.vn//MediaUpload/Org/2026/02/06/doanviettien16-9-21-13.jpg"
      }
    ]
  };

  const roomTemplates = [
    { id: "room-science", roomTitle: "Khoa học & sáng chế", discipline: "Khoa học & sáng chế", theme: "science" },
    { id: "room-sports", roomTitle: "Thể thao & thành tích", discipline: "Thể thao", theme: "sports" },
    { id: "room-culture", roomTitle: "Văn hóa & biểu diễn", discipline: "Văn hóa & nghệ thuật", theme: "culture" },
    { id: "room-community", roomTitle: "Cộng đồng & cống hiến", discipline: "Cộng đồng", theme: "community" }
  ].map(room => ({
    ...room,
    name: "",
    role: "",
    portraitUrl: "",
    modelUrl: null,
    modelScale: 1,
    modelPosition: [0, .76, 4],
    recordTitle: "",
    biography: "",
    status: "draft",
    artworks: []
  }));

  window.GAB_SHOWROOM_DATA = {
    storageKey: "gab-showroom-rooms-v1",
    defaultRooms: [vietTienRoom, ...roomTemplates]
  };
})();
