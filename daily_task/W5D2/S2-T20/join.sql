
 select m.*, l.* from members m inner join loans l on l.member_id = m.member_id;

 select m.*, l.*, b.* from members m inner join loans l on l.member_id = m.member_id inner join books b on b.book_id = l.book_id;

 select m.* from members as m left join loans as l on l.member_id = m.member_id where l.member_id is NULL;

 select b.author, b.book_id, b1.book_id from books as b join books as b1 on b1.author = b.author and b1.book_id > b.book_id;