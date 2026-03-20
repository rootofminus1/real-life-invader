INSERT INTO users (username, password_hash, bio, is_admin, profile_pic) VALUES
('test',    '5f4dcc3b5aa765d61d8327deb882cf99', 'Test user', 0, 'dummy.webp'),
('admin',   '5f4dcc3b5aa765d61d8327deb882cf99', 'Admin', 1, 'dummy.webp'),
('michael', '5f4dcc3b5aa765d61d8327deb882cf99', 'Retired... sort of.', 0, 'michael.jpg'),
('trevor',  '5f4dcc3b5aa765d61d8327deb882cf99', 'Chaos is a lifestyle.', 0, 'trevor.webp'),
('franklin','5f4dcc3b5aa765d61d8327deb882cf99', 'Trying to go legit.', 0, 'franklin.png'),
('lester',  '5f4dcc3b5aa765d61d8327deb882cf99', 'Information is power.', 0, 'lester.png'),
('amanda',  '5f4dcc3b5aa765d61d8327deb882cf99', 'Living my best life.', 0, 'amanda.jpg');



INSERT INTO posts (user_id, content) VALUES
(3, 'Just moved back to Los Santos. What could go wrong?'),
(4, 'Anyone seen my plane?'),
(5, 'Big moves coming soon. Stay tuned.'),
(6, 'Remember: trust no one.'),
(7, 'Yoga fixes everything.'),
(4, 'Why is everyone so annoying???'),
(3, 'Family therapy again...'),
(5, 'New business opportunity 👀'),
(6, 'Data breach? Not my problem.'),
(4, '<script>alert("xss")</script>');